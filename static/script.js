const palette = ['#b18cf5','#f28bc8','#65d6a1','#ffb27d','#72b9ed','#e7d477','#e58f8f','#8ed8d0'];
let chart;
const $ = id => document.getElementById(id);
$('clusters').addEventListener('input', e => $('clusterValue').textContent = e.target.value);
$('csvFile').addEventListener('change', e => $('fileName').textContent = e.target.files[0]?.name || 'No file selected');

function drawChart(data) {
  const datasets = [];
  for (let i=0; i<data.cluster_count; i++) {
    const points = data.points.filter(p => p.cluster === i).map(p => ({x:p.tempo,y:p.energy, song:p.song}));
    datasets.push({label:`Cluster ${i+1}`,data:points,backgroundColor:palette[i%palette.length],pointRadius:6,pointHoverRadius:9});
  }
  if (chart) chart.destroy();
  chart = new Chart($('scatterChart'), {
    type:'scatter',data:{datasets},
    options:{responsive:true,maintainAspectRatio:false,plugins:{legend:{display:false},tooltip:{callbacks:{label:c=>`${c.raw.song}: ${c.raw.x} BPM · Energy ${c.raw.y}`}}},
      scales:{x:{title:{display:true,text:'Tempo (BPM)',color:'#8e879e'},grid:{color:'#292637'},ticks:{color:'#898397'}},
      y:{title:{display:true,text:'Energy (0–1)',color:'#8e879e'},min:0,max:1,grid:{color:'#292637'},ticks:{color:'#898397'}}}}
  });
}
function showResults(data) {
  $('songCount').textContent = data.total;
  $('clusterCount').textContent = data.cluster_count;
  $('silhouette').textContent = data.silhouette ?? 'N/A';
  $('resultNote').textContent = `${data.total} songs · ${data.cluster_count} groups found`;
  drawChart(data);
  $('clusterCards').innerHTML = data.groups.map((g,i)=>`
    <article class="cluster-card">
      <div class="cluster-top"><span class="cluster-number"><i class="cluster-dot" style="background:${palette[i%palette.length]}"></i>GROUP ${String(i+1).padStart(2,'0')}</span><span class="cluster-number">${g.count} TRACKS</span></div>
      <h4>${escapeHtml(g.name)}</h4><p>${escapeHtml(g.description)}</p>
      <div class="cluster-metrics"><span>AVG. TEMPO<b>${g.avg_tempo} BPM</b></span><span>AVG. ENERGY<b>${g.avg_energy}</b></span></div>
      <div class="song-list">${g.songs.map(s=>`<div class="song-row"><span>${escapeHtml(s.song)} · ${escapeHtml(s.artist)}</span><small>${s.tempo} BPM</small></div>`).join('')}</div>
    </article>`).join('');
}
function escapeHtml(value){return String(value).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));}
async function loadDemo(){
  $('message').textContent='Loading demo songs…';
  try{const r=await fetch('/api/demo');const d=await r.json();showResults(d);$('message').textContent='Demo dataset loaded successfully.';}
  catch(e){$('message').textContent='Could not load demo data. Is the Python server running?';}
}
$('demoBtn').addEventListener('click',loadDemo);
$('uploadForm').addEventListener('submit',async e=>{
  e.preventDefault();
  const file=$('csvFile').files[0]; if(!file){$('message').textContent='Please select a CSV file.';return;}
  const form=new FormData();form.append('file',file);form.append('clusters',$('clusters').value);
  $('runBtn').disabled=true;$('runBtn').textContent='Analysing…';$('message').textContent='Running K-Means clustering…';
  try{const r=await fetch('/api/cluster',{method:'POST',body:form});const d=await r.json();if(!r.ok)throw new Error(d.error||'Something went wrong');showResults(d);$('message').textContent='Clustering completed successfully!';}
  catch(err){$('message').textContent=err.message;}
  finally{$('runBtn').disabled=false;$('runBtn').innerHTML='Run K-Means <span>↗</span>';}
});
loadDemo();
