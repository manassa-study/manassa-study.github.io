(function(){
"use strict";
var SB_URL="https://bkqyroqdhkfofoevicjg.supabase.co";
var SB_KEY="sb_publishable_mmRkRsFroni2dgiF8eTXtQ__WGqONmH";
var COURSES=[
 {key:"madkhal-fiqh-v1",title:"المدخل إلى الفقه الإسلامي",topic_total:31,card_total:186},
 {key:"munazara-rashidiya-v1",title:"المناظرة الرشيدية",topic_total:27,card_total:169},
 {key:"tafsir-muqaran-v1",title:"دراسة التفسير المقارن",topic_total:22,card_total:26},
 {key:"takhreej-asaneed-v1",title:"التخريج ودراسة الأسانيد",topic_total:29,card_total:163},
 {key:"tareekh-tafseer-v1",title:"دراسة تاريخ التفسير",topic_total:43,card_total:179},
 {key:"tajweed-3-v1",title:"التلاوة والحفظ والتجويد ٣",topic_total:22,card_total:118},
 {key:"hidayat-hikma-v1",title:"هداية الحكمة",topic_total:22,card_total:163},
 {key:"hidaya-1-v1",title:"الهداية: الطهارات والصلاة",topic_total:37,card_total:122},
 {key:"baydawi-1-v1",title:"تفسير البيضاوي: الفاتحة والبقرة",topic_total:41,card_total:103},
 {key:"minhaj-1-v1",title:"منهاج العابدين: العلم والتوبة",topic_total:21,card_total:75},
 {key:"nur-mubin-1-v1",title:"النور المبين: الإلهيات",topic_total:19,card_total:69},
 {key:"nur-mubin-2-v1",title:"النور المبين: النبوات",topic_total:17,card_total:76}
];
var $=function(id){return document.getElementById(id)};
var status=$("admin-status"),auth=$("admin-auth"),dashboard=$("admin-dashboard");
var currentAccount=$("current-account"),signin=$("admin-signin"),signout=$("admin-signout");
var search=$("student-search"),sort=$("student-sort"),tbody=$("student-rows");
var prev=$("page-prev"),next=$("page-next"),pageLabel=$("page-label");
var details=$("student-details"),detailBody=$("student-detail-body");
var client=null,rows=[],selected=null,page=0,pageSize=25,generation=0,authEventSeen=false;
function object(value){return value&&typeof value==="object"&&!Array.isArray(value)?value:{}}
function number(value){return new Intl.NumberFormat("ar").format(Number(value)||0)}
function date(value,withTime){if(!value)return"لم يُسجّل بعد";var d=new Date(value);if(Number.isNaN(d.getTime()))return"لم يُسجّل بعد";return new Intl.DateTimeFormat("ar",{dateStyle:"medium",...(withTime?{timeStyle:"short"}:{})}).format(d)}
function elapsed(value){if(!value)return"لم يُسجّل بعد";var d=new Date(value).getTime();if(!Number.isFinite(d))return"لم يُسجّل بعد";var delta=Date.now()-d;if(delta<0)return"غير متاح";var minutes=Math.floor(delta/60000);if(minutes<60)return"منذ "+number(Math.max(1,minutes))+" دقيقة";var hours=Math.floor(minutes/60);if(hours<24)return"منذ "+number(hours)+" ساعة";var days=Math.floor(hours/24);if(days<30)return"منذ "+number(days)+" يوم";return date(value,false)}
function showStatus(text,isError){status.textContent=text;status.classList.toggle("error",!!isError);status.hidden=!text}
function clean(){rows=[];selected=null;tbody.textContent="";$("admin-kpis").textContent="";$("course-summary").textContent="";detailBody.textContent="";dashboard.hidden=true;details.hidden=true;currentAccount.textContent="";auth.hidden=true}
function userName(row){return String(row.name||"").trim()||"طالب بلا اسم"}
function courseData(row,key){return object(object(row.courses)[key])}
function numeric(value){var n=Number(value);return Number.isFinite(n)&&n>0?Math.floor(n):0}
function metricCard(value,label){var box=document.createElement("div");box.className="kpi";var n=document.createElement("strong");n.textContent=number(value);var l=document.createElement("span");l.textContent=label;box.append(n,l);return box}
function courseCard(course,totals){var box=document.createElement("article");box.className="course-card";var h=document.createElement("h3");h.textContent=course.title;box.appendChild(h);var stats=document.createElement("div");stats.className="course-stats";[["visits","زيارة مسجلة"],["completed","مطالب مكتملة"],["mastered","بطاقات متقنة"],["quiz_attempts","محاولات"]].forEach(function(pair){var item=document.createElement("div");item.className="course-stat";var n=document.createElement("strong");n.textContent=number(totals[pair[0]]);var l=document.createElement("span");l.textContent=pair[1];item.append(n,l);stats.appendChild(item)});box.appendChild(stats);return box}
function totalsFor(row){var total={visits:0,completed:0,mastered:0,quiz_attempts:0};COURSES.forEach(function(course){var item=courseData(row,course.key);Object.keys(total).forEach(function(key){total[key]+=numeric(item[key])})});return total}
function renderSummary(){
 var root=$("admin-kpis");root.textContent="";
 var now=Date.now(),day=86400000,activeDay=0,activeWeek=0,joinedWeek=0;
 rows.forEach(function(row){var activity=row.last_activity_at?new Date(row.last_activity_at).getTime():NaN,joined=row.registered_at?new Date(row.registered_at).getTime():NaN;if(Number.isFinite(activity)&&activity>=now-day&&activity<=now+60000)activeDay++;if(Number.isFinite(activity)&&activity>=now-7*day&&activity<=now+60000)activeWeek++;if(Number.isFinite(joined)&&joined>=now-7*day&&joined<=now+60000)joinedWeek++});
 var allVisits=rows.reduce(function(sum,row){return sum+totalsFor(row).visits},0);[[rows.length,"حساباً مسجلاً"],[allVisits,"زيارة مقرر مسجلة"],[activeDay,"نشط خلال آخر ٢٤ ساعة"],[activeWeek,"نشط خلال آخر ٧ أيام"],[joinedWeek,"حساباً جديداً هذا الأسبوع"]].forEach(function(x){root.appendChild(metricCard(x[0],x[1]))});
 var coursesRoot=$("course-summary");coursesRoot.textContent="";
 COURSES.forEach(function(course){var t={visits:0,completed:0,mastered:0,quiz_attempts:0};rows.forEach(function(row){var d=courseData(row,course.key);Object.keys(t).forEach(function(k){t[k]+=numeric(d[k])})});coursesRoot.appendChild(courseCard(course,t))});
}
function filteredRows(){
 var q=search.value.trim().toLocaleLowerCase(),filtered=rows.filter(function(row){return !q||(userName(row)+" "+(row.email||"")).toLocaleLowerCase().includes(q)});
 var by=sort.value;
 filtered.sort(function(a,b){if(by==="name")return userName(a).localeCompare(userName(b),"ar");if(by==="registered")return new Date(b.registered_at||0)-new Date(a.registered_at||0);return new Date(b.last_activity_at||0)-new Date(a.last_activity_at||0)||new Date(b.registered_at||0)-new Date(a.registered_at||0)});
 return filtered
}
function renderTable(){
 var filtered=filteredRows(),pages=Math.max(1,Math.ceil(filtered.length/pageSize));page=Math.min(page,pages-1);var start=page*pageSize;tbody.textContent="";
 filtered.slice(start,start+pageSize).forEach(function(row){
  var tr=document.createElement("tr"),name=document.createElement("td");name.className="person";name.textContent=userName(row);tr.appendChild(name);
  var email=document.createElement("td");email.className="email";email.textContent=row.email||"—";tr.appendChild(email);
  var joined=document.createElement("td");joined.className="numeric";joined.textContent=date(row.registered_at,false);tr.appendChild(joined);
  var activity=document.createElement("td");activity.className="activity";if(row.last_activity_at){var dot=document.createElement("span");dot.className="activity-dot";dot.setAttribute("aria-hidden","true");activity.appendChild(dot)}activity.appendChild(document.createTextNode(elapsed(row.last_activity_at)));tr.appendChild(activity);
  var t=totalsFor(row);["completed","mastered","quiz_attempts","visits"].forEach(function(k){var cell=document.createElement("td");cell.className="numeric";cell.textContent=number(t[k]);tr.appendChild(cell)});
  var action=document.createElement("td"),button=document.createElement("button");button.type="button";button.className="details-button";button.textContent="عرض التفاصيل";button.addEventListener("click",function(){showDetails(row)});action.appendChild(button);tr.appendChild(action);tbody.appendChild(tr)
 });
 if(!filtered.length){var tr=document.createElement("tr"),td=document.createElement("td");td.colSpan=9;td.className="empty";td.textContent=rows.length?"لا توجد نتائج مطابقة.":"لا توجد حسابات مسجلة.";tr.appendChild(td);tbody.appendChild(tr)}
 pageLabel.textContent=number(filtered.length?start+1:0)+"–"+number(Math.min(start+pageSize,filtered.length))+" من "+number(filtered.length);
 prev.disabled=page<=0;next.disabled=page>=pages-1;
 if(selected&&!filtered.some(function(row){return row.user_id===selected.user_id})){selected=null;details.hidden=true}
}
function metricLine(label,value){var p=document.createElement("p");p.textContent=label+": "+value;return p}
function percent(value,total){return total>0?Math.min(100,Math.round(value/total*100)):0}
function showDetails(row){
 selected=row;details.hidden=false;detailBody.textContent="";
 var head=document.createElement("div");head.className="detail-head";var left=document.createElement("div"),title=document.createElement("h2");title.textContent=userName(row);left.appendChild(title);var email=document.createElement("div");email.className="detail-meta";email.dir="ltr";email.style.textAlign="right";email.textContent=row.email||"لا يوجد بريد محفوظ";left.appendChild(email);head.appendChild(left);
 var close=document.createElement("button");close.type="button";close.className="button";close.textContent="إغلاق";close.addEventListener("click",function(){selected=null;details.hidden=true});head.appendChild(close);detailBody.appendChild(head);
 var meta=document.createElement("p");meta.className="detail-meta";meta.textContent="تاريخ التسجيل: "+date(row.registered_at,true)+" · آخر نشاط مسجّل: "+(row.last_activity_at?date(row.last_activity_at,true):"لم يُسجّل بعد");detailBody.appendChild(meta);
 var grid=document.createElement("div");grid.className="detail-courses";COURSES.forEach(function(course){
  var data=courseData(row,course.key),card=document.createElement("article");card.className="detail-course";var h=document.createElement("h3");h.textContent=course.title;card.appendChild(h);
  var done=numeric(data.completed),doneTotal=numeric(course.topic_total),mastered=numeric(data.mastered),masteredTotal=numeric(course.card_total);
  card.appendChild(metricLine("المطالب المكتملة",number(done)+" / "+number(doneTotal)+" ("+number(percent(done,doneTotal))+"٪)"));
  var doneBar=document.createElement("progress");doneBar.max=100;doneBar.value=percent(done,doneTotal);doneBar.setAttribute("aria-label","نسبة إكمال مطالب "+course.title);card.appendChild(doneBar);
  card.appendChild(metricLine("البطاقات المتقنة",number(mastered)+" / "+number(masteredTotal)+" ("+number(percent(mastered,masteredTotal))+"٪)"));
  var masteryBar=document.createElement("progress");masteryBar.max=100;masteryBar.value=percent(mastered,masteredTotal);masteryBar.setAttribute("aria-label","نسبة إتقان بطاقات "+course.title);card.appendChild(masteryBar);
  card.appendChild(metricLine("محاولات الاختبار المحفوظة",number(data.quiz_attempts)));
  card.appendChild(metricLine("زيارات المقرر المسجلة",number(data.visit_count)));
  card.appendChild(metricLine("آخر زيارة",data.last_visited_at?date(data.last_visited_at,true):"لا توجد زيارة مسجلة بعد"));
  card.appendChild(metricLine("آخر حفظ للتقدم",data.updated_at?date(data.updated_at,true):"لا يوجد تقدم محفوظ بعد"));
  grid.appendChild(card)
 });detailBody.appendChild(grid);
 details.scrollIntoView({behavior:"smooth",block:"start"})
}
function render(data){rows=Array.isArray(data)?data.map(function(row){return Object.assign({},row,{courses:object(row.courses)})}):[];dashboard.hidden=false;renderSummary();renderTable();showStatus("",false)}
function shouldForwardLegacy(session){
 if(location.pathname!=="/Tafseer/admin.html")return false;
 if(session&&session.user){location.replace("/admin.html");return true}
 var callbackPending=/(?:[?&]code=|#(?:access_token|error)=)/.test(location.search+location.hash);
 if(!callbackPending){location.replace("/admin.html");return true}
 return false
}
function load(session){
 if(shouldForwardLegacy(session))return;
 var ticket=++generation,account=session&&session.user;
 clean();
 if(!account){auth.hidden=false;signin.hidden=false;signout.hidden=true;$("refresh").hidden=true;showStatus("سجّل الدخول بحساب المدير لعرض لوحة المتابعة.",false);currentAccount.textContent="";return}
 auth.hidden=false;signin.hidden=true;signout.hidden=false;$("refresh").hidden=false;currentAccount.textContent=account.email||"حساب مسجّل";showStatus("جارٍ التحقق من صلاحية المدير وتحميل الملخص…",false);
 client.rpc("admin_student_overview_with_visits").then(function(result){
  if(ticket!==generation)return;
  if(result.error){if(result.error.code==="42501"){showStatus("هذا الحساب غير مخوّل لعرض بيانات الطلاب.",true)}else{showStatus("تعذّر تحميل لوحة المتابعة. حاول مرة أخرى بعد قليل.",true)}return}
  render(result.data||[])
 }).catch(function(){if(ticket===generation)showStatus("تعذّر الاتصال بقاعدة البيانات. تحقق من الاتصال ثم أعد المحاولة.",true)})
}
function init(){
 if(!window.supabase||!window.supabase.createClient){showStatus("تعذّر تجهيز تسجيل الدخول. أعد تحميل الصفحة لاحقاً.",true);signin.disabled=true;return}
 try{client=window.supabase.createClient(SB_URL,SB_KEY,{auth:{persistSession:true,detectSessionInUrl:true,flowType:"pkce",storageKey:"study-auth"}})}catch(e){showStatus("تعذّر تجهيز تسجيل الدخول.",true);return}
 signin.addEventListener("click",function(){signin.disabled=true;client.auth.signInWithOAuth({provider:"google",options:{redirectTo:location.origin+"/Tafseer/admin.html",queryParams:{prompt:"select_account"}}}).then(function(r){signin.disabled=false;if(r.error)showStatus("تعذّر بدء تسجيل الدخول. حاول مرة أخرى.",true)}).catch(function(){signin.disabled=false;showStatus("تعذّر بدء تسجيل الدخول. حاول مرة أخرى.",true)})});
 signout.addEventListener("click",function(){signout.disabled=true;client.auth.signOut().then(function(r){signout.disabled=false;if(r.error)showStatus("تعذّر تسجيل الخروج.",true)}).catch(function(){signout.disabled=false;showStatus("تعذّر تسجيل الخروج.",true)})});
 search.addEventListener("input",function(){page=0;renderTable()});sort.addEventListener("change",function(){page=0;renderTable()});
 prev.addEventListener("click",function(){page=Math.max(0,page-1);renderTable()});next.addEventListener("click",function(){page++;renderTable()});
 $("refresh").addEventListener("click",function(){client.auth.getSession().then(function(r){if(r.error)showStatus("تعذّر التحقق من الجلسة.",true);else load(r.data.session)}).catch(function(){showStatus("تعذّر التحقق من الجلسة.",true)})});
 client.auth.onAuthStateChange(function(event,session){authEventSeen=true;setTimeout(function(){load(session)},0)});
 client.auth.getSession().then(function(result){if(authEventSeen)return;if(result.error)showStatus("تعذّر التحقق من الجلسة. حاول تسجيل الدخول مجدداً.",true);else load(result.data&&result.data.session)}).catch(function(){if(!authEventSeen)showStatus("تعذّر التحقق من الجلسة.",true)})
}
init();
})();