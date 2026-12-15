/* Copyright (c) 2026 Rayyan Anwar */
(() => {
 if("serviceWorker" in navigator&&(location.protocol==="https:"||location.hostname==="localhost")){
  window.addEventListener("load",()=>navigator.serviceWorker.register("./sw.js",{scope:"./"}).catch(error=>console.warn("CACE offline support could not be enabled:",error)));
 }
 let installPrompt=null;
 window.addEventListener("beforeinstallprompt",event=>{
  event.preventDefault();installPrompt=event;
  const button=document.getElementById("install-app-btn");
  if(!button)return;
  button.hidden=false;
  button.addEventListener("click",async()=>{
   if(!installPrompt)return;
   installPrompt.prompt();await installPrompt.userChoice;installPrompt=null;button.hidden=true;
  },{once:true});
 });
 window.addEventListener("appinstalled",()=>{
  installPrompt=null;const button=document.getElementById("install-app-btn");if(button)button.hidden=true;
 });
})();
