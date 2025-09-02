const chatEl=document.getElementById("chat");
const chatForm=document.getElementById("chatForm");
const trainForm=document.getElementById("trainForm");
function appendMessage(text,who="bot"){
    const div=document.createElement("div");div.className="msg";
    const span=document.createElement("span");span.className="bubble "+(who==="user"?"user":"bot");
    span.innerText=text;div.appendChild(span);chatEl.appendChild(div);chatEl.scrollTop=chatEl.scrollHeight;}
chatForm.addEventListener("submit",async e=>{e.preventDefault();
const msg=document.getElementById("message").value.trim();if(!msg)return;
appendMessage(msg,"user");document.getElementById("message").value="";
appendMessage("… thinking","bot");
try{const res=await fetch("/chat",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({message:msg})});
const data=await res.json();chatEl.lastChild.remove();appendMessage(data.reply,"bot");}catch(e){appendMessage("Error contacting server: "+e,"bot");}});
trainForm.addEventListener("submit",async e=>{e.preventDefault();
const msg=document.getElementById("trainMsg").value.trim();
const label=document.getElementById("trainLabel").value.trim();
if(!msg||!label)return;
try{const res=await fetch("/chat",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({message:msg,train_new:true,label:label})});
const data=await res.json();appendMessage("Trained: "+data.reply,"bot");
document.getElementById("trainMsg").value="";document.getElementById("trainLabel").value="";}catch(e){appendMessage("Training failed: "+e,"bot");}});