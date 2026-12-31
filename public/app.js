const $=id=>document.getElementById(id),all=q=>[...document.querySelectorAll(q)];
const end=d=>new Date(d+"T23:59:59"),E="opportunitiesworldwidesupport@gmail.com";
// hide expired listings and label urgent ones
all("a.row").forEach(r=>{let d=r.dataset.date;if(r.dataset.step2&&Date.now()>end(d))d=r.dataset.date=r.dataset.step2;const n=(end(d)-Date.now())/864e5;if(n<0)r.remove();else if(n<=30)r.querySelector(".tag").textContent="Closing soon"});
all("#soon .row").slice(3).forEach(r=>r.remove());
function draw(){const v=i=>$(i).value,q=v("q").toLowerCase(),a=+v("age");let n=0;
all("#list .row").forEach(r=>{const d=r.dataset,ok=(!q||r.textContent.toLowerCase().includes(q))&&(!v("cat")||d.cat==v("cat"))&&(!v("from")||!d.elig||d.elig.split("|").includes(v("from")))&&(!v("to")||d.dest==v("to"))&&(!v("fund")||d.fund==v("fund"))&&(!v("lvl")||d.level==v("lvl")||d.level=="Any level")&&(!a||a>=+d.min&&a<=+d.max);r.hidden=!ok;n+=ok});
$("count").textContent=n+(n==1?" listing":" listings")+(n?"":". Try setting a filter back to Any.")}
if($("f")){const p=new URLSearchParams(location.search);["cat","from","to"].forEach(k=>$(k).value=p.get(k)||"");$("f").addEventListener("input",draw);draw()}
if($("go"))$("go").onclick=()=>location.href="/explore?"+new URLSearchParams({cat:$("hCat").value,from:$("hFrom").value,to:$("hTo").value});
all("main form").forEach(f=>f.onsubmit=e=>{e.preventDefault();const body=[...f.querySelectorAll("label")].map(l=>l.firstChild.textContent.trim()+": "+l.querySelector("input,select,textarea").value).join("\n");
const a=document.createElement("a");a.className="btn";a.textContent="Open email";a.href="mailto:"+E+"?subject="+encodeURIComponent(f.dataset.subject||document.querySelector("h1").textContent)+"&body="+encodeURIComponent(body);
f.querySelector("[role=status]").replaceChildren("Not sent yet. Open the email and press send, or write to "+E+". ",a)});
if($("rb"))$("rb").onclick=()=>$("report").hidden=!$("report").hidden;
if(window.IntersectionObserver&&!matchMedia("(prefers-reduced-motion: reduce)").matches){const io=new IntersectionObserver(es=>es.filter(e=>e.isIntersecting).forEach((e,i)=>{io.unobserve(e.target);e.target.animate([{opacity:0,translate:"0 36px"},{opacity:1,translate:"0 0"}],{duration:600,delay:i*90,easing:"ease-out",fill:"backwards"})}),{threshold:.15});all(".feat a,.abt>*,.cats a,.stats,#soon .row").forEach(e=>io.observe(e))}
