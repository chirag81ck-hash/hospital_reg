const $ = (s) => document.querySelector(s);
const form = $('#patientForm'), dialog = $('#patientDialog');
let editingId = null, searchTimer, patientCache = [], currentPage = 1;
let pageSize = 8;
let pendingImport = [];
let importFinished = false;
let directoryPreferences={};
try{directoryPreferences=JSON.parse(localStorage.getItem('caredesk-directory')||'{}')||{}}catch{}
if(['recent','name','appointment'].includes(directoryPreferences.sort))$('#sortBy').value=directoryPreferences.sort;
if(['all','scheduled','upcoming'].includes(directoryPreferences.appointmentFilter))$('#filterBy').value=directoryPreferences.appointmentFilter;
if([8,16,32].includes(Number(directoryPreferences.pageSize))){pageSize=Number(directoryPreferences.pageSize);$('#pageSize').value=String(pageSize)}
const esc = (s='') => String(s).replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const initials = (name='') => name.trim().split(/\s+/).slice(0,2).map(v=>v[0]||'').join('').toUpperCase() || 'PT';
$('#today').textContent = new Intl.DateTimeFormat('en-IN',{weekday:'short',day:'numeric',month:'short',year:'numeric'}).format(new Date());

async function api(url, options={}) {
  const response = await fetch(url, {...options, headers:{'Content-Type':'application/json',...(options.headers||{})}});
  const data = response.headers.get('content-type')?.includes('json') ? await response.json() : null;
  if (!response.ok) throw new Error(data?.error || `Request failed (${response.status})`);
  return data;
}
async function loadHealth(){const status=$('#healthStatus');try{const health=await api('/api/health');status.dataset.status=health.status==='ok'?'online':'offline';$('#healthLabel').textContent=health.status==='ok'?'System healthy':'System issue'}catch{status.dataset.status='offline';$('#healthLabel').textContent='Connection issue'}}
function toast(message){const el=$('#toast');el.textContent=message;el.classList.add('show');clearTimeout(toast.timer);toast.timer=setTimeout(()=>el.classList.remove('show'),2600)}
function saveDirectoryPreferences(){directoryPreferences={sort:$('#sortBy').value,appointmentFilter:$('#filterBy').value,doctor:$('#doctorFilter').value,pageSize};try{localStorage.setItem('caredesk-directory',JSON.stringify(directoryPreferences))}catch{}}
function renderBreakdown(selector,rows,labelKey,emptyMessage){const list=$(selector);if(!rows.length){list.innerHTML=`<div class="activity-empty">${emptyMessage}</div>`;return}const max=rows[0].count||1;list.innerHTML=rows.map(item=>`<div class="condition-stat"><div class="condition-stat-head"><span>${esc(item[labelKey])}</span><b>${item.count}</b></div><div class="condition-track"><span style="width:${Math.max(5,Math.round(item.count/max*100))}%"></span></div></div>`).join('')}
async function loadStats(){try{const s=await api('/api/stats');$('#totalPatients').textContent=s.total;$('#todayAppointments').textContent=s.appointments_today;$('#weekAppointments').textContent=s.appointments_this_week;$('#doctorCount').textContent=s.doctors;const doctorFilter=$('#doctorFilter'),selected=directoryPreferences.doctor||doctorFilter.value;doctorFilter.innerHTML='<option value="all">All doctors</option>'+s.doctor_list.map(d=>`<option value="${esc(d.doctor)}">${esc(d.doctor)} · ${d.count}</option>`).join('');doctorFilter.value=s.doctor_list.some(d=>d.doctor===selected)?selected:'all';directoryPreferences.doctor=doctorFilter.value;$('#doctorFilterLabel').hidden=!s.doctor_list.length;$('#doctorSuggestions').innerHTML=s.doctor_list.map(d=>`<option value="${esc(d.doctor)}"></option>`).join('');renderBreakdown('#conditionBreakdown',s.conditions,'name','Condition insights appear after patient records are added.');renderBreakdown('#doctorWorkload',s.doctor_list,'doctor','Caseloads appear when doctors are assigned.')}catch(e){toast(e.message)}}
async function loadActivity(){try{const data=await api('/api/activity?limit=8');$('#activityRows').innerHTML=data.activities.length?data.activities.map(a=>`<div class="activity-row"><span class="activity-mark ${esc(a.action)}">${a.action==='deleted'?'−':a.action==='updated'?'↻':'+'}</span><div class="activity-copy"><b>${esc(a.patient_name)}</b><span>${esc(a.action)} patient record · ${esc(a.patient_id)}</span></div><time>${esc(formatDate(a.created_at))}</time></div>`).join(''):'<div class="activity-empty">No activity yet. Patient record changes will appear here.</div>'}catch(e){$('#activityRows').innerHTML='<div class="activity-empty">Activity history is currently unavailable.</div>'}}
async function loadUpcoming(){try{const data=await api('/api/appointments/upcoming?limit=5');$('#agendaCount').textContent=`${data.appointments.length} upcoming`;$('#upcomingAppointments').innerHTML=data.appointments.length?data.appointments.map(p=>`<button type="button" class="agenda-item" data-view="${esc(p.id)}"><time>${esc(formatDate(p.appointment))}</time><span class="agenda-copy"><b>${esc(p.name)}</b><small>${esc(p.doctor||'Doctor not assigned')} · ${esc(p.id)}</small></span><span class="agenda-arrow" aria-hidden="true">›</span></button>`).join(''):'<div class="activity-empty">No upcoming visits are scheduled.</div>'}catch{$('#agendaCount').textContent='Unavailable';$('#upcomingAppointments').innerHTML='<div class="activity-empty">Appointment schedule is currently unavailable.</div>'}}
async function loadPatients(){
  const q=$('#search').value.trim();
  const body=$('#patientRows');
  $('#patients').setAttribute('aria-busy','true');
  try{
    const result=await api('/api/patients'+(q?'?q='+encodeURIComponent(q):''));
    patientCache=result.patients;
    renderPatients();
    await loadStats();
    renderPatients();
    await loadActivity();
    await loadUpcoming();
  }catch(e){
    patientCache=[];
    $('#emptyState').classList.remove('show');
    $('#recordCount').textContent='Unavailable';
    $('#tableSummary').textContent='Patient records could not be loaded';
    body.style.display='';
    body.innerHTML='<tr><td colspan="7"><div class="load-error"><span>Unable to load patient records.</span><button type="button" class="button button-outline" data-retry>Try again</button></div></td></tr>';
    toast(e.message);
  }finally{$('#patients').removeAttribute('aria-busy')}
}
function renderPatients(){
    const sort=$('#sortBy').value;
    const filter=$('#filterBy').value;
    const doctor=$('#doctorFilter').value;
    const now=Date.now();
    const records=patientCache.filter(p=>{
      if(doctor!=='all'&&p.doctor!==doctor)return false;
      if(filter==='scheduled')return !!p.appointment;
      if(filter==='upcoming')return !!p.appointment&&Date.parse(p.appointment)>=now;
      return true;
    });
    if(sort==='name')records.sort((a,b)=>a.name.localeCompare(b.name));
    if(sort==='appointment')records.sort((a,b)=>{const av=a.appointment?Date.parse(a.appointment):Infinity,bv=b.appointment?Date.parse(b.appointment):Infinity;return av-bv});
    const pageCount=Math.max(1,Math.ceil(records.length/pageSize));currentPage=Math.min(currentPage,pageCount);
    const start=(currentPage-1)*pageSize,pageRecords=records.slice(start,start+pageSize);
    $('#recordCount').textContent=`${records.length} ${records.length===1?'record':'records'}`;
    $('#tableSummary').textContent=records.length?`Showing ${start+1}–${Math.min(start+pageSize,records.length)} of ${records.length} patients`:'Showing 0 patients';
    $('#pageLabel').textContent=`Page ${currentPage} of ${pageCount}`;
    $('#previousPage').disabled=currentPage===1;$('#nextPage').disabled=currentPage===pageCount;
    $('#pagination').hidden=records.length<=pageSize;
    const body=$('#patientRows');body.innerHTML=pageRecords.map(p=>`<tr>
      <td><div class="person"><div class="avatar">${esc(initials(p.name))}</div><div><button class="patient-view" data-view="${esc(p.id)}">${esc(p.name)}</button><div class="person-phone">${p.phone?`<a class="phone-link" href="tel:${encodeURIComponent(p.phone)}">${esc(p.phone)}</a>`:'No phone added'}</div></div></div></td>
      <td><span class="id-pill">${esc(p.id)}</span></td><td>${esc(p.age)}${p.gender?' · '+esc(p.gender):''}</td>
      <td><span class="condition ${p.disease?'has-condition':''}" title="${esc(p.disease)}">${esc(p.disease||'Not specified')}</span></td><td class="doctor-cell">${p.doctor?`<span class="doctor-badge">${esc(p.doctor)}</span>`:'—'}</td>
      <td class="appointment-cell">${p.appointment?appointmentLabel(p.appointment):'—'}</td><td><div class="row-actions"><button class="icon-button" aria-label="Edit ${esc(p.name)}" title="Edit patient" data-edit="${esc(p.id)}">✎</button><button class="icon-button delete" aria-label="Delete ${esc(p.name)}" title="Delete patient" data-delete="${esc(p.id)}">×</button></div></td></tr>`).join('');
    const empty=records.length===0;
    $('#emptyState').classList.toggle('show',empty);
    body.style.display=empty?'none':'';
    const hasQuery=$('#search').value.trim(),hasFilter=$('#filterBy').value!=='all'||$('#doctorFilter').value!=='all';
    $('#emptyState b').textContent=hasQuery?'No matching patients':hasFilter?'No patients match this filter':'No patient records yet';
    $('#emptyState span').textContent=hasQuery?'Try another name, ID, phone, or condition.':hasFilter?'Adjust the doctor or appointment filters.':'Register your first patient to get started.';
    $('#clearFilters').hidden=!(hasQuery||hasFilter);
    $('#emptyAdd').hidden=hasQuery||hasFilter;
}
function formatDate(value){if(!value)return '—';const d=new Date(value);return Number.isNaN(+d)?value:new Intl.DateTimeFormat('en-IN',{day:'numeric',month:'short',hour:'numeric',minute:'2-digit'}).format(d)}
function appointmentLabel(value){const date=new Date(value);if(Number.isNaN(+date))return `<span class="appointment-badge">${esc(value)}</span>`;const today=new Date();const sameDay=date.getFullYear()===today.getFullYear()&&date.getMonth()===today.getMonth()&&date.getDate()===today.getDate();const state=sameDay?'today':date>Date.now()?'upcoming':'past';return `<span class="appointment-badge ${state}">${esc(sameDay?'Today':state==='upcoming'?'Upcoming':'Past')} · ${esc(formatDate(value))}</span>`}
function openForm(patient=null){editingId=patient?.id||null;form.reset();$('#formError').textContent='';$('#formTitle').textContent=editingId?'Edit patient':'Register a patient';$('#formEyebrow').textContent=editingId?'UPDATE RECORD':'NEW RECORD';$('#saveButton').textContent=editingId?'Save changes':'Save patient';form.elements.id.readOnly=!!editingId;$('#generateId').hidden=!!editingId;if(patient)for(const key of ['id','name','age','gender','phone','doctor','disease','address'])form.elements[key].value=patient[key]||'';if(patient?.appointment){const d=new Date(patient.appointment);if(!Number.isNaN(+d)){const local=new Date(d.getTime()-d.getTimezoneOffset()*60000);form.elements.appointment.value=local.toISOString().slice(0,16)}else form.elements.appointment.value=patient.appointment}dialog.showModal();if(!editingId){form.elements.id.focus();suggestPatientId()}}
async function suggestPatientId(){try{const result=await api('/api/patients/next-id');if(!editingId&&!form.elements.id.value)form.elements.id.value=result.id}catch(e){toast('Could not generate a patient ID: '+e.message)}}
async function editPatient(id){try{const data=await api('/api/patients/'+encodeURIComponent(id));openForm(data.patient)}catch(e){toast(e.message)}}
let detailPatientId=null;
async function showPatient(id){try{const {patient:p}=await api('/api/patients/'+encodeURIComponent(id));detailPatientId=p.id;$('#detailName').textContent=p.name;const fields=[['Patient ID',p.id],['Age',p.age],['Gender',p.gender],['Phone',p.phone],['Address',p.address],['Condition',p.disease],['Doctor',p.doctor],['Appointment',formatDate(p.appointment)]];$('#detailFields').innerHTML=fields.map(([label,value])=>`<div class="detail-field"><span>${esc(label)}</span><b>${esc(value||'—')}</b></div>`).join('');$('#detailDialog').showModal()}catch(e){toast(e.message)}}
$('#newPatient').onclick=$('#addPatient').onclick=$('#emptyAdd').onclick=()=>openForm();
$('#closeDialog').onclick=$('#cancelDialog').onclick=()=>dialog.close();
$('#closeDetail').onclick=$('#detailClose').onclick=()=>$('#detailDialog').close();
$('#printDetail').onclick=()=>window.print();
$('#detailEdit').onclick=()=>{const id=detailPatientId;$('#detailDialog').close();if(id)editPatient(id)};
$('#generateId').onclick=suggestPatientId;
dialog.addEventListener('click',e=>{if(e.target===dialog)dialog.close()});
$('#search').addEventListener('input',()=>{currentPage=1;clearTimeout(searchTimer);searchTimer=setTimeout(loadPatients,180)});
window.addEventListener('keydown',e=>{if(e.ctrlKey&&e.key.toLowerCase()==='k'){e.preventDefault();$('#search').focus()}} ,true);
$('#sortBy').addEventListener('change',()=>{currentPage=1;saveDirectoryPreferences();renderPatients()});
$('#filterBy').addEventListener('change',()=>{currentPage=1;saveDirectoryPreferences();renderPatients()});
$('#clearFilters').onclick=()=>{$('#search').value='';$('#filterBy').value='all';$('#doctorFilter').value='all';currentPage=1;saveDirectoryPreferences();loadPatients()};
$('#doctorFilter').addEventListener('change',()=>{currentPage=1;saveDirectoryPreferences();renderPatients()});
$('#exportCsv').addEventListener('click',()=>{const params=new URLSearchParams();if($('#search').value.trim())params.set('q',$('#search').value.trim());params.set('filter',$('#filterBy').value);if($('#doctorFilter').value!=='all')params.set('doctor',$('#doctorFilter').value);params.set('sort',$('#sortBy').value);$('#exportCsv').href='/api/patients/export?'+params.toString()});
$('#previousPage').onclick=()=>{if(currentPage>1){currentPage--;renderPatients()}};
$('#nextPage').onclick=()=>{currentPage++;renderPatients()};
$('#pageSize').addEventListener('change',e=>{pageSize=Number(e.target.value);currentPage=1;saveDirectoryPreferences();renderPatients()});
$('#importCsv').onclick=()=>$('#csvFile').click();
function parseCsv(text){
  text=text.replace(/^\uFEFF/,'');const rows=[];let row=[],cell='',quoted=false;
  for(let i=0;i<text.length;i++){const ch=text[i];if(quoted){if(ch==='"'&&text[i+1]==='"'){cell+='"';i++}else if(ch==='"')quoted=false;else cell+=ch}else if(ch==='"'&&cell==='')quoted=true;else if(ch===','){row.push(cell.trim());cell=''}else if(ch==='\n'||ch==='\r'){if(ch==='\r'&&text[i+1]==='\n')i++;row.push(cell.trim());if(row.some(v=>v!==''))rows.push(row);row=[];cell=''}else cell+=ch}
  if(quoted)throw new Error('CSV has an unmatched quote');row.push(cell.trim());if(row.some(v=>v!==''))rows.push(row);if(rows.length<2)throw new Error('CSV must include a header and at least one patient row');
  const aliases={patient_id:'id',mrn:'id',patient_name:'name',full_name:'name',age_years:'age',sex:'gender',mobile:'phone',mobile_number:'phone',phone_number:'phone',contact_number:'phone',condition:'disease',diagnosis:'disease',assigned_doctor:'doctor',physician:'doctor',appointment_date:'appointment',appointment_datetime:'appointment',scheduled_at:'appointment'};
  const headers=rows.shift().map(v=>v.trim().toLowerCase().replace(/[^a-z0-9]+/g,'_').replace(/^_|_$/g,'')).map(v=>aliases[v]||v);
  const required=['id','name','age'];for(const key of required)if(!headers.includes(key))throw new Error(`CSV is missing the required "${key}" column (common alternatives like Patient ID or Full Name are supported)`);
  return rows.map(cols=>Object.fromEntries(headers.map((h,i)=>[h,cols[i]||'']))).map(r=>({id:r.id,name:r.name,age:r.age,gender:r.gender||'',phone:r.phone||'',address:r.address||'',disease:r.disease||'',doctor:r.doctor||'',appointment:r.appointment||''}));
}
$('#csvFile').addEventListener('change',async e=>{const file=e.target.files[0];e.target.value='';if(!file)return;if(file.size>5_000_000){toast('CSV file must be 5 MB or smaller');return}try{pendingImport=parseCsv(await file.text());importFinished=false;$('#cancelImport').hidden=false;$('#importSummary').textContent=`${pendingImport.length} patient rows found in ${file.name}. Review the preview before importing.`;$('#importPreview').innerHTML=pendingImport.slice(0,5).map(p=>`<div class="preview-row"><span class="id-pill">${esc(p.id||'Missing ID')}</span><b>${esc(p.name||'Missing name')}</b><span>Age ${esc(p.age||'—')}</span></div>`).join('')+(pendingImport.length>5?`<div class="preview-more">and ${pendingImport.length-5} more rows</div>`:'');$('#confirmImport').textContent=`Import ${pendingImport.length} rows`;$('#importDialog').showModal()}catch(err){toast(err.message)}});
$('#closeImport').onclick=$('#cancelImport').onclick=()=>{$('#importDialog').close();pendingImport=[];importFinished=false};
$('#confirmImport').onclick=async()=>{
  if(importFinished){$('#importDialog').close();pendingImport=[];importFinished=false;return}
  if(!pendingImport.length)return;
  const button=$('#confirmImport');button.disabled=true;
  try{
    const result=await api('/api/patients/import',{method:'POST',body:JSON.stringify({patients:pendingImport})});
    loadPatients();
    $('#importSummary').textContent=`Import complete: ${result.imported} added, ${result.skipped} skipped.`;
    $('#importPreview').innerHTML=result.errors.length?result.errors.map(error=>`<div class="import-result-error">${esc(error)}</div>`).join('')+(result.skipped>result.errors.length?`<div class="preview-more">${result.skipped-result.errors.length} additional skipped rows.</div>`:''):`<div class="import-result-success">All patient rows were imported successfully.</div>`;
    $('#cancelImport').hidden=true;button.textContent='Done';importFinished=true;
  }catch(err){toast(err.message)}finally{button.disabled=false}
};
$('#patientRows').addEventListener('click',async e=>{if(e.target.closest('[data-retry]')){loadPatients();return}const view=e.target.closest('[data-view]'),edit=e.target.closest('[data-edit]'),del=e.target.closest('[data-delete]');if(view)showPatient(view.dataset.view);if(edit)editPatient(edit.dataset.edit);if(del){const id=del.dataset.delete;if(!confirm(`Delete patient ${id}? This cannot be undone.`))return;try{await api('/api/patients/'+encodeURIComponent(id),{method:'DELETE'});toast('Patient record deleted');loadPatients()}catch(err){toast(err.message)}}});
$('#upcomingAppointments').addEventListener('click',e=>{const view=e.target.closest('[data-view]');if(view)showPatient(view.dataset.view)});
form.addEventListener('submit',async e=>{e.preventDefault();$('#formError').textContent='';const data=Object.fromEntries(new FormData(form).entries());if(data.appointment)data.appointment=new Date(data.appointment).toISOString();try{await api(editingId?'/api/patients/'+encodeURIComponent(editingId):'/api/patients',{method:editingId?'PUT':'POST',body:JSON.stringify(data)});dialog.close();toast(editingId?'Patient details updated':'Patient registered successfully');loadPatients()}catch(err){$('#formError').textContent=err.message}});
$('#healthStatus').addEventListener('click',loadHealth);
loadHealth();setInterval(loadHealth,30000);
loadPatients();
