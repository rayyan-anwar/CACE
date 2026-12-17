// Copyright (c) 2026 Rayyan Anwar
const $=id=>document.getElementById(id);let profile=null,latestReport=null,activeCpuWorker=null,cancelActiveBenchmark=null,activeGpuCancel=null;
function status(id,text,neutral=false){const el=$(id);el.textContent=text;el.className="status-pill"+(neutral?" neutral":"")}
function cpuBenchmark(size,repeats,timeoutMs=45000){return new Promise((resolve,reject)=>{const code=`self.onmessage=({data})=>{const {size,repeats}=data;try{const a=new Float32Array(size),b=new Float32Array(size);for(let i=0;i<size;i++){a[i]=(i%997)/997;b[i]=(i%991)/991}const samples=[];let checksum=0,c=null;for(let r=0;r<repeats;r++){const start=performance.now();c=new Float32Array(size);for(let i=0;i<size;i++)c[i]=a[i]+b[i];samples.push(performance.now()-start);checksum=0;for(let i=0;i<Math.min(1000,size);i++)checksum+=c[i]}let mismatches=0,maxAbsError=0;for(let i=0;i<size;i++){const error=Math.abs(c[i]-(a[i]+b[i]));if(error>1e-6)mismatches++;if(error>maxAbsError)maxAbsError=error}samples.sort((x,y)=>x-y);const median=samples[Math.floor(samples.length/2)];postMessage({backend:"CPU · JavaScript",median_ms:median,best_ms:samples[0],worst_ms:samples[samples.length-1],elements_per_second:size/(median/1000),checksum,size,repeats,correctness:{passed:mismatches===0,mismatches,max_abs_error:maxAbsError,checked_elements:size}})}catch(e){postMessage({error:e.message})}};`;const url=URL.createObjectURL(new Blob([code],{type:"text/javascript"})),worker=new Worker(url);activeCpuWorker=worker;let settled=false;const cleanup=()=>{if(settled)return;settled=true;clearTimeout(timer);worker.terminate();URL.revokeObjectURL(url);if(activeCpuWorker===worker)activeCpuWorker=null;cancelActiveBenchmark=null};const timer=setTimeout(()=>{cleanup();reject(new Error("CPU benchmark timed out; its Web Worker was terminated."))},timeoutMs);cancelActiveBenchmark=()=>{cleanup();const error=new Error("Benchmark cancelled by user.");error.name="AbortError";reject(error)};worker.onmessage=e=>{cleanup();e.data.error?reject(Error(e.data.error)):resolve(e.data)};worker.onerror=e=>{cleanup();reject(Error(e.message||"CPU worker failed"))};worker.postMessage({size,repeats})})}
function cancelCpuBenchmark(){if(cancelActiveBenchmark)cancelActiveBenchmark();if(activeGpuCancel)activeGpuCancel()}
async function gpuBenchmark(size,repeats,timeoutMs=45000){
 const deadline=Date.now()+timeoutMs;let device=null,cancelled=false,buffers=[];
 let rejectCancel;
 const cancellation=new Promise((_,reject)=>{rejectCancel=()=>{cancelled=true;device?.destroy();const error=Error("Benchmark cancelled by user.");error.name="AbortError";reject(error)}});activeGpuCancel=rejectCancel;
 const wait=promise=>{const remaining=deadline-Date.now();if(remaining<=0){device?.destroy();throw Error("WebGPU benchmark timed out; GPU device was released.")}let timer;return Promise.race([promise,cancellation,new Promise((_,reject)=>{timer=setTimeout(()=>{device?.destroy();reject(Error("WebGPU benchmark timed out; GPU device was released."))},remaining)})]).finally(()=>clearTimeout(timer))};
 try{
  if(!navigator.gpu||!isSecureContext)throw Error("WebGPU is not available in this browser context.");
  const adapter=await wait(navigator.gpu.requestAdapter());if(!adapter)throw Error("No compatible WebGPU adapter was returned.");
  if(size*4>adapter.limits.maxBufferSize)throw Error("Selected workload exceeds this adapter's buffer limit.");
  const deviceRequest=adapter.requestDevice().then(created=>{device=created;if(cancelled||Date.now()>=deadline)created.destroy();return created});
  device=await wait(deviceRequest);
  const a=new Float32Array(size),b=new Float32Array(size);for(let i=0;i<size;i++){a[i]=(i%997)/997;b[i]=(i%991)/991}
  const inputA=device.createBuffer({size:a.byteLength,usage:GPUBufferUsage.STORAGE|GPUBufferUsage.COPY_DST}),inputB=device.createBuffer({size:b.byteLength,usage:GPUBufferUsage.STORAGE|GPUBufferUsage.COPY_DST}),output=device.createBuffer({size:a.byteLength,usage:GPUBufferUsage.STORAGE|GPUBufferUsage.COPY_SRC}),readback=device.createBuffer({size:a.byteLength,usage:GPUBufferUsage.COPY_DST|GPUBufferUsage.MAP_READ});buffers=[inputA,inputB,output,readback];
  device.queue.writeBuffer(inputA,0,a);device.queue.writeBuffer(inputB,0,b);
  const shader=device.createShaderModule({code:`@group(0) @binding(0) var<storage,read> a:array<f32>;@group(0) @binding(1) var<storage,read> b:array<f32>;@group(0) @binding(2) var<storage,read_write> out:array<f32>;@compute @workgroup_size(256) fn main(@builtin(global_invocation_id) id:vec3<u32>){let i=id.x;if(i<arrayLength(&out)){out[i]=a[i]+b[i];}}`}),pipeline=device.createComputePipeline({layout:"auto",compute:{module:shader,entryPoint:"main"}}),bind=device.createBindGroup({layout:pipeline.getBindGroupLayout(0),entries:[{binding:0,resource:{buffer:inputA}},{binding:1,resource:{buffer:inputB}},{binding:2,resource:{buffer:output}}]});
  const dispatch=()=>{const enc=device.createCommandEncoder(),pass=enc.beginComputePass();pass.setPipeline(pipeline);pass.setBindGroup(0,bind);pass.dispatchWorkgroups(Math.ceil(size/256));pass.end();return enc.finish()};
  device.queue.submit([dispatch()]);await wait(device.queue.onSubmittedWorkDone());const samples=[];
  for(let i=0;i<repeats;i++){const start=performance.now();device.queue.submit([dispatch()]);await wait(device.queue.onSubmittedWorkDone());samples.push(performance.now()-start)}
  const copy=device.createCommandEncoder();copy.copyBufferToBuffer(output,0,readback,0,a.byteLength);device.queue.submit([copy.finish()]);await wait(readback.mapAsync(GPUMapMode.READ));
  const values=new Float32Array(readback.getMappedRange().slice(0));let checksum=0,mismatches=0,maxAbsError=0;
  for(let i=0;i<size;i++){const error=Math.abs(values[i]-(a[i]+b[i]));if(error>1e-5)mismatches++;if(error>maxAbsError)maxAbsError=error;if(i<1000)checksum+=values[i]}
  readback.unmap();const sorted=[...samples].sort((x,y)=>x-y),median=sorted[Math.floor(sorted.length/2)];
  return{backend:"GPU · WebGPU",median_ms:median,best_ms:sorted[0],worst_ms:sorted[sorted.length-1],elements_per_second:size/(median/1000),checksum,size,repeats,correctness:{passed:mismatches===0,mismatches,max_abs_error:maxAbsError,checked_elements:size}}
 }finally{if(activeGpuCancel===rejectCancel)activeGpuCancel=null;buffers.forEach(buffer=>{try{buffer.destroy()}catch{}});device?.destroy()}
}
function renderResults(results){const table=document.createElement("table");table.className="result-table";const head=document.createElement("thead"),hr=document.createElement("tr");["Backend","Median time","Throughput","Correctness"].forEach(x=>{const th=document.createElement("th");th.textContent=x;hr.append(th)});head.append(hr);const body=document.createElement("tbody");results.forEach(r=>{const tr=document.createElement("tr");[r.backend,r.median_ms.toFixed(2)+" ms",(r.elements_per_second/1e6).toFixed(2)+" M elem/s",r.correctness?(r.correctness.passed?"Passed · "+r.correctness.checked_elements.toLocaleString()+" checked":"Failed · "+r.correctness.mismatches+" mismatches"):"Not verified"].forEach(x=>{const td=document.createElement("td");td.textContent=x;tr.append(td)});body.append(tr)});table.append(head,body);$("results").className="";$("results").replaceChildren(table);$("result-actions").classList.remove("hidden")}
async function runBenchmark(){const button=$("run-btn"),cancelButton=$("cancel-btn"),size=Number($("vector-size").value),repeats=Number($("repeats").value);button.disabled=true;cancelButton.classList.remove("hidden");button.textContent="Running workload…";status("run-status","Running CPU worker",true);const results=[],errors=[];let cancelled=false;try{try{results.push(await cpuBenchmark(size,repeats))}catch(e){if(e.name==="AbortError")cancelled=true;else errors.push("CPU: "+e.message)}if(!cancelled){try{results.push(await gpuBenchmark(size,repeats))}catch(e){if(e.name==="AbortError")cancelled=true;else errors.push("WebGPU: "+e.message)}}const device=profile||await analyzeDevice();const hasGpu=results.some(r=>String(r.backend).toLowerCase().includes("webgpu"));latestReport={schema:"cace.device-report",schema_version:"1.2",generated_at:new Date().toISOString(),source_revision:null,platform:{name:"Web",version:device.browser||null,architecture:device.platform||null},device:{logical_cores:device.logical_cpu_threads||null,device_memory_gb_estimate:device.device_memory_gb_estimate||null},capabilities:{cpu_benchmark:true,gpu_benchmark:device.webgpu_supported===true?hasGpu:device.webgpu_supported===false?false:null,cuda:null,directml:null,apk_metadata_inspection:null,thermal_data:null},benchmarks:results.map(r=>({name:"vector_add",status:r.correctness&&!r.correctness.passed?"failed":"completed",backend:r.backend,duration_ms:r.median_ms,throughput:r.elements_per_second,unit:"elements_per_second",details:{size:r.size,repeats:r.repeats,checksum:r.checksum,correctness:r.correctness||null}})),limitations:["Browser reports only browser-exposed device facts; CPU topology, physical memory, GPU identity, drivers and native app compatibility are not fully accessible.","Short benchmark samples are not sustained-performance guarantees.",...(cancelled?["Benchmark was cancelled by the user."]:[]),...errors.map(e=>"Unavailable benchmark path: "+e)],privacy:{local_only:true,uploaded:false,redacted:true}};if(results.length){renderResults(results);status("run-status",cancelled?"Benchmark cancelled":results.length===2?"CPU + WebGPU complete":"CPU complete · GPU unavailable",cancelled||results.length===1)}else{$("results").textContent=cancelled?"Benchmark cancelled.":errors.join(" | ");status("run-status",cancelled?"Cancelled":"Run failed",true)}if(errors.length&&results.length){const p=document.createElement("p");p.className="fine-print";p.textContent=errors.join(" · ");$("results").append(p)}}finally{cancelButton.classList.add("hidden");button.disabled=false;button.textContent="Run benchmark →"}}
function downloadReport(){if(!latestReport)return;const url=URL.createObjectURL(new Blob([JSON.stringify(latestReport,null,2)],{type:"application/json"})),a=document.createElement("a");a.href=url;a.download="cace-benchmark-"+Date.now()+".json";a.click();URL.revokeObjectURL(url)}
function prepareFeedback(e){e.preventDefault();const message=$("feedback-message").value.trim();if(!message){$("feedback-message").focus();return}const type=$("feedback-type").value,body=["## Feedback type",type,"","## Description",message];if($("include-report").checked&&latestReport)body.push("","## Benchmark and device report","```json",JSON.stringify(latestReport,null,2),"```");body.push("","Submitted through the CACE browser app.");const url="https://github.com/rayyan-anwar/CACE/issues/new?title="+encodeURIComponent("[CACE feedback] "+type)+"&body="+encodeURIComponent(body.join("\n"));window.open(url,"_blank","noopener,noreferrer")}
$("analyze-btn").addEventListener("click",()=>analyzeDevice().catch(e=>{status("profile-status","Analysis failed",true);$("device-profile").textContent=e.message;const button=$("analyze-btn");button.disabled=false;button.classList.remove("is-analyzing");button.textContent="Retry analysis"}));$("run-btn").addEventListener("click",runBenchmark);$("cancel-btn").addEventListener("click",cancelCpuBenchmark);$("download-btn").addEventListener("click",downloadReport);$("share-btn").addEventListener("click",()=>$("feedback").scrollIntoView({behavior:"smooth"}));$("feedback-form").addEventListener("submit",prepareFeedback);$("footer-year").textContent=new Date().getFullYear();

// Persistent light/dark appearance preference.
(function initTheme(){
 const root=document.documentElement,button=$("theme-toggle"),label=button?.querySelector(".theme-toggle-label"),icon=button?.querySelector(".theme-toggle-icon");
 if(!button)return;
 let saved="light";
 try{saved=localStorage.getItem("cace-theme")||"light"}catch{}
 const apply=theme=>{
  const dark=theme==="dark";
  root.dataset.theme=dark?"dark":"light";
  root.style.colorScheme=dark?"dark":"light";
  button.setAttribute("aria-pressed",String(dark));
  button.setAttribute("aria-label",dark?"Switch to light mode":"Switch to dark mode");
  if(label)label.textContent=dark?"Light mode":"Dark mode";
  if(icon)icon.textContent=dark?"☀":"☾";
  const meta=document.querySelector('meta[name="theme-color"]');
  if(meta)meta.content=dark?"#20251f":"#f1efe8";
 };
 apply(saved==="dark"?"dark":"light");
 button.addEventListener("click",()=>{
  const next=root.dataset.theme==="dark"?"light":"dark";
  apply(next);
  try{localStorage.setItem("cace-theme",next)}catch{}
 });
})();
const menuToggle=$("menu-toggle"),siteNav=$("site-nav");menuToggle.addEventListener("click",()=>{const open=menuToggle.getAttribute("aria-expanded")!=="true";menuToggle.setAttribute("aria-expanded",String(open));menuToggle.setAttribute("aria-label",open?"Close navigation":"Open navigation");siteNav.classList.toggle("is-open",open)});siteNav.querySelectorAll("a").forEach(link=>link.addEventListener("click",()=>{siteNav.classList.remove("is-open");menuToggle.setAttribute("aria-expanded","false");menuToggle.setAttribute("aria-label","Open navigation")}));
analyzeDevice().catch(()=>{});

/* Device suitability analysis: capability detection, not a hardware guarantee. */
async function analyzeDevice(){
 const button=$("analyze-btn"),verdict=$("device-verdict");
 button.classList.add("is-analyzing");button.disabled=true;button.innerHTML='Analyzing device <span aria-hidden="true">⟳</span>';
 status("profile-status","Scanning device",true);
 const secure=window.isSecureContext,threads=Number(navigator.hardwareConcurrency)||null;
 const memory=Number(navigator.deviceMemory)||null;
 const ua=navigator.userAgent||"",browser=ua.includes("Edg/")?"Microsoft Edge":ua.includes("Chrome/")?"Chrome / Chromium":ua.includes("Firefox/")?"Firefox":ua.includes("Safari/")?"Safari":"Unknown browser";
 let gpu={supported:!!navigator.gpu,adapter:false,description:"WebGPU API unavailable"};
 if(navigator.gpu&&secure){try{const adapter=await navigator.gpu.requestAdapter();gpu.adapter=!!adapter;if(adapter){const info=adapter.info||{};gpu.description=[info.vendor,info.architecture,info.device].filter(Boolean).join(" · ")||"Compatible adapter detected"}}catch(error){gpu.description="WebGPU detection blocked by browser or driver"}}
 else if(!secure&&navigator.gpu)gpu.description="HTTPS or localhost is required";
 const small=threads!==null&&threads<=2||memory!==null&&memory<=2;
 const heavy=threads!==null&&threads>=8&&memory!==null&&memory>=8;
 const recommended=small?250000:heavy?2000000:1000000;
 const suitability=threads===null?"Browser CPU execution is supported; hardware capacity is not fully exposed.":small?"Basic CPU benchmark should run. Use Light workload to reduce memory and heat.":heavy?"This device reports stronger browser resources. Standard and Heavy CPU workloads are reasonable starting points.":"Standard CPU benchmark should run; start with the default workload.";
 profile={analyzed_at:new Date().toISOString(),browser,platform:navigator.userAgentData?.platform||navigator.platform||"Hidden by browser",logical_cpu_threads:threads,device_memory_gb_estimate:memory,language:navigator.language||null,online:navigator.onLine,secure_context:secure,webgpu_supported:gpu.supported,webgpu_adapter_detected:gpu.adapter,webgpu_adapter_description:gpu.description,local_ai_model_runtime:false,device_suitability:threads===null?"CPU-ready; capacity unknown":small?"CPU-ready; light workload recommended":heavy?"CPU-ready; standard/heavy workload possible":"CPU-ready; standard workload recommended",recommended_workload_size:recommended};
 const rows=[["Browser",browser],["Platform",profile.platform],["Logical CPU threads",threads||"Not exposed"],["Memory estimate",memory?memory+" GB (browser estimate)":"Not exposed"],["Connection",navigator.onLine?"Online":"Offline"],["Secure context",secure?"Yes":"No"]];
 $("device-profile").replaceChildren(...rows.map(([k,v])=>{const row=document.createElement("div");row.className="metric-row";const a=document.createElement("span"),b=document.createElement("strong");a.textContent=k;b.textContent=v;row.append(a,b);return row}));
 const caps=[["JavaScript CPU benchmark","Supported",true],["Light workload (250k)","Recommended on all compatible modern browsers",true],["Standard workload (1m)",small?"Possible; test with caution":"Recommended",!small],["Heavy workload (2m)",heavy?"Reasonable starting point": "May be slow or memory-intensive",heavy],["WebGPU API",gpu.supported?"Available":"Unavailable",gpu.supported],["WebGPU adapter",gpu.adapter?"Detected":"Not detected",gpu.adapter],["Native CUDA / desktop apps","Cannot be tested in a browser",false],["Local AI model runtime","Not included in this web app",false]];
 $("capability-list").replaceChildren(...caps.map(([k,v,ok])=>{const row=document.createElement("div");row.className="cap-row";const a=document.createElement("span"),b=document.createElement("b");a.textContent=k;b.textContent=v;b.className=ok?"good":"muted";row.append(a,b);return row}));
 verdict.dataset.state=small?"limited":"ready";
 verdict.replaceChildren();const strong=document.createElement("strong"),detail=document.createElement("span");strong.textContent=small?"Compatible, use Light mode":gpu.adapter?"CPU ready · WebGPU adapter detected":"CPU benchmark ready";detail.textContent=suitability+" Recommended workload: "+(recommended/1000000).toFixed(recommended%1000000?2:0)+"M elements. GPU support is optional; CUDA and native software compatibility cannot be verified from this website.";verdict.append(strong,detail);
 $("vector-size").value=String(recommended);
 status("profile-status","Analysis complete");status("webgpu-status",gpu.adapter?"WebGPU adapter found":"WebGPU unavailable",!gpu.adapter);
 button.classList.remove("is-analyzing");button.disabled=false;button.innerHTML='Analyze again <span aria-hidden="true">↗</span>';
 return profile;
}
