"""Authenticated catalog workspace (server-side role checks are authoritative)."""
def workspace_html():
    return """<!doctype html><html lang="id"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Liliang | Supplier Document Center</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#f4f7fc;color:#17304f;font:14px system-ui,sans-serif}
header{background:#102546;color:white;padding:20px 5%;display:flex;justify-content:space-between;align-items:center;gap:15px}header a{color:white}
main{max-width:1250px;margin:auto;padding:24px}section{background:white;border:1px solid #e0e9f3;border-radius:14px;padding:20px;margin-bottom:16px}
h1{margin:0;font-size:23px}h2{font-size:17px;margin:0 0 14px}p{line-height:1.5;color:#53677d}
button,input,textarea,select{font:inherit;padding:10px;border:1px solid #cbd7e5;border-radius:8px}
button{background:#176d78;color:white;cursor:pointer;border:0}button:disabled{opacity:.5;cursor:default}
textarea{width:100%;min-height:90px}label{display:block;margin:10px 0 6px;font-weight:600}
.stats{display:grid;grid-template-columns:repeat(3,1fr);gap:12px}.stat{background:#edf4f8;padding:16px;border-radius:10px}.stat strong{display:block;font-size:26px}
.scroll{overflow:auto;max-height:440px}table{border-collapse:collapse;width:100%;text-align:left}td,th{padding:11px;border-bottom:1px solid #e6edf2;vertical-align:top}th{position:sticky;top:0;background:#e8eff6}td button{padding:5px 9px}
pre{white-space:pre-wrap;overflow-wrap:anywhere;background:#edf4f8;padding:14px;border-radius:8px}
#message{white-space:pre-wrap}#status{font-weight:600}.row{display:flex;gap:10px;flex-wrap:wrap;align-items:center}
@media(max-width:600px){main{padding:12px}.stats{grid-template-columns:1fr}header{padding:15px}}
</style></head><body><header><h1>Supplier Document Center</h1><a href="/workspace">Kembali ke ERP</a></header>
<main><section><div class="row"><strong id="who">Memeriksa sesi...</strong><a href="/workspace" id="login" hidden>Login ERP</a></div>
<p id="message" role="status"></p></section>
<div id="workspace" hidden><section><h2>Riwayat katalog hasil review pemilik</h2><div id="history"></div></section>
<section><h2>Impor teks katalog</h2><p>Gunakan teks asli (.txt). Data hanya disimpan setelah admin/manager mencatat pernyataan pemilik. Tidak mengubah master produk, stok atau verifikasi TDS/COA/SDS.</p>
<input id="file" type="file" accept=".txt,text/plain"><label for="source">Teks sumber</label><textarea id="source"></textarea>
<div class="row"><button id="preview">Ekstrak katalog</button></div>
<div id="attest" hidden><label for="statement">Pernyataan pemilik yang dicatat</label><textarea id="statement" placeholder="Seluruh produk dalam potongan katalog ini telah direview pemilik."></textarea>
<button id="save">Simpan review pemilik</button></div></section>
<section><h2>AI Verification Workspace — PDF</h2><p>Pratinjau ekstraksi C1 dari PDF TDS, COA, SDS. Maksimal 5 MiB dan 25 halaman. Gunakan hanya dokumen yang diizinkan perusahaan. PDF scan memerlukan OCR lokal yang belum aktif pada hosting ini. Tidak ada pengiriman ke LLM eksternal atau persetujuan otomatis.</p>
<label for="pdfFile">Dokumen PDF</label><input type="file" id="pdfFile" accept=".pdf,application/pdf"><button id="pdfRun">Ekstrak PDF</button>
<p id="pdfStatus" role="status"></p><div class="row"><button id="pdfSave" hidden>Simpan hasil ekstraksi</button><button id="pdfHistoryRefresh">Muat riwayat PDF</button></div><p>Hasil dan hash disimpan privat; file PDF asli tidak disimpan. Bukan persetujuan Technical.</p><div id="pdfHistory"></div><div id="pdfResult" hidden><div class="stats"><div class="stat">Jenis dokumen<strong id="pdfType">—</strong></div><div class="stat">Halaman teks<strong id="pdfPages">—</strong></div><div class="stat">Kandidat field<strong id="pdfCount">—</strong></div></div>
<div id="linkPanel" hidden><h3>Pemeriksaan kecocokan katalog (C3)</h3><p>Buka katalog tersimpan, pilih kode produk dan tanggal pemeriksaan. Hasil hanya pemeriksaan awal, bukan persetujuan Technical.</p><label for="linkProduct">Kode produk</label><select id="linkProduct"></select><label for="linkDate">Tanggal pemeriksaan</label><input id="linkDate" type="date"><button id="linkRun">Periksa kecocokan</button><pre id="linkResults" role="status"></pre></div><p id="pdfHash" style="overflow-wrap:anywhere"></p><pre id="pdfWarnings"></pre><div class="scroll"><table><thead><tr><th>Field / metadata</th><th>Nilai sumber</th><th>Halaman</th><th>Kutipan</th></tr></thead><tbody id="pdfRows"></tbody></table></div></div></section>
<section><h2>Technical Validation — C3 (Pratinjau)</h2><p>Buka katalog hasil review dan hasil ekstraksi PDF tersimpan, lalu pilih kode produk. Kecocokan kode tidak membuktikan identitas supplier atau persetujuan Technical.</p>
<label for="linkProduct">Produk dari katalog tersimpan</label><select id="linkProduct"><option value="">Pilih produk</option></select>
<label for="linkDate">Tanggal acuan validasi</label><input type="date" id="linkDate"><button id="linkRun">Periksa keterkaitan dokumen</button>
<p id="linkStatus" role="status"></p><div class="scroll"><table><thead><tr><th>Field</th><th>Halaman</th><th>Temuan kandidat</th><th>Alasan</th></tr></thead><tbody id="linkRows"></tbody></table></div></section>
<section><h2>Catalog Review Workspace</h2><div class="stats"><div class="stat">Produk<strong id="count">0</strong></div><div class="stat">Direview pemilik<strong id="reviewed">0</strong></div><div class="stat">Catatan format aktif<strong id="flags">0</strong></div></div>
<p id="status"></p><label for="search">Cari produk</label><input id="search" placeholder="Kode, nama atau pemakaian"><div class="scroll"><table><thead><tr><th>Kode</th><th>Produk</th><th>Jenis</th><th>Pemakaian</th><th>Komposisi (sumber)</th><th>Status</th><th>Bukti</th></tr></thead><tbody id="rows"></tbody></table></div>
<h3>Bukti sumber</h3><pre id="evidence">Pilih produk untuk melihat kutipan.</pre></section></div></main>
<script>
"use strict";
const $=id=>document.getElementById(id), root="/v1/research/supplier-documents/";
let dataset=null, previewSource=null, user=null, uploadedText=null, sourceVersion=0;
const token=sessionStorage.getItem("liliang_token")||"";
async function api(path,body){
 const opts={headers:{"Authorization":"Bearer "+token,"Content-Type":"application/json"},cache:"no-store"};
 if(body!==undefined){opts.method="POST";opts.body=JSON.stringify(body)}
 const res=await fetch(path,opts);if(!res.ok){if(res.status===401){$("login").hidden=false;$("workspace").hidden=true}throw Error("Permintaan gagal (HTTP "+res.status+").")}
 return res.json();
}
function msg(value){$("message").textContent=value}
function display(data){
 dataset=data;updateLinkProducts();resetLink();$("count").textContent=data.rows.length;$("reviewed").textContent=data.rows.filter(r=>r.review_status==="OWNER_REVIEWED").length;
 $("flags").textContent=data.rows.reduce((n,r)=>n+(r.flags||[]).length,0);
 $("status").textContent=data.owner_review?.recorded_in_erp?"Tersimpan — Direview Pemilik": "Pratinjau — belum disimpan. Kesalahan parser: "+data.issues.length;
 renderRows();$("evidence").textContent="Pilih produk untuk melihat kutipan.";
}
function renderRows(){
 const query=$("search").value.toLowerCase(), body=$("rows");body.replaceChildren();
 for(const r of dataset?.rows||[]){
 if(![r.product_code,r.product_name,r.application_raw].join(" ").toLowerCase().includes(query))continue;
 const tr=document.createElement("tr");
 for(const val of [r.product_code,r.product_name,r.product_type,r.application_raw,r.composition_column_raw,r.review_status==="OWNER_REVIEWED"?"Direview Pemilik":"Belum direview"]){const td=document.createElement("td");td.textContent=val;tr.append(td)}
 const td=document.createElement("td"), b=document.createElement("button");b.textContent="Lihat";b.onclick=()=>{$("evidence").textContent="Baris "+r.line_start+"–"+r.line_end+"\\n"+r.source_quote+"\\nCatatan format arsip: "+(r.archived_format_notes||[]).join(", ")};td.append(b);tr.append(td);body.append(tr);
 }
}
async function history(){
 const entries=await api(root+"reviews"), el=$("history");el.replaceChildren();
 if(!entries.length){el.textContent="Belum ada katalog tersimpan.";return}
 for(const item of entries){const p=document.createElement("p"), b=document.createElement("button");b.textContent="Buka "+item.row_count+" produk • "+item.recorded_at;
 b.onclick=async()=>{try{previewSource=null;$("attest").hidden=true;display(await api(root+"reviews/"+encodeURIComponent(item.source_sha256)))}catch(e){msg(e.message)}};p.append(b);el.append(p)}
}
$("search").oninput=renderRows;
$("file").onchange=async()=>{const version=++sourceVersion;uploadedText=null;previewSource=null;$("attest").hidden=true;$("preview").disabled=true;try{const f=$("file").files[0];if(!f)return;if(f.size>500000)throw Error("File terlalu besar.");const raw=new TextDecoder("utf-8",{fatal:true,ignoreBOM:true}).decode(await f.arrayBuffer());if(version!==sourceVersion)return;uploadedText=raw;$("source").value=raw;msg("File dimuat. Hash akan menggunakan teks UTF-8 asli, termasuk format akhir baris.")}catch(e){msg(e.message)}finally{$("preview").disabled=false}};
$("source").oninput=()=>{sourceVersion++;uploadedText=null;previewSource=null;$("attest").hidden=true;msg("Teks diedit; ekstrak ulang untuk membuat hash versi baru.")};
$("preview").onclick=async()=>{const version=++sourceVersion, snapshot=uploadedText??$("source").value;previewSource=null;$("attest").hidden=true;$("preview").disabled=true;try{const result=await api(root+"catalog-preview",{source_text:snapshot});if(version!==sourceVersion)return;previewSource=snapshot;display(result);$("attest").hidden=!(["admin","manager"].includes(user.role)&&dataset.rows.length&&!dataset.issues.length);msg("Pratinjau berhasil.")}catch(e){if(version===sourceVersion){previewSource=null;$("attest").hidden=true;msg(e.message)}}finally{$("preview").disabled=false}};
$("save").onclick=async()=>{if(!previewSource||!dataset)return;try{$("save").disabled=true;const result=await api(root+"owner-review",{source_text:previewSource,source_sha256:dataset.source_sha256,row_count:dataset.rows.length,owner_attestation:$("statement").value});display(result.dataset);$("attest").hidden=true;previewSource=null;msg(result.created?"Review tersimpan dan tercatat dalam audit.":"Review sudah tersimpan; tidak dibuat duplikat.");await history()}catch(e){msg(e.message)}finally{$("save").disabled=false}};
(async()=>{try{if(!token)throw Error("Silakan login ERP.");user=await api("/v1/auth/me");if(!["admin","manager","technical"].includes(user.role))throw Error("Role Anda tidak memiliki akses.");$("who").textContent=user.name+" • "+user.role;$("workspace").hidden=false;await history()}catch(e){msg(e.message);$("login").hidden=false}})();


let pdfSnapshot=null, savedPDF=null;
function displayPDF(d){
 currentPDF=d;syncLink();
 savedPDF=d.persisted?d:null;resetLink();
 $("pdfRows").replaceChildren();
 $("pdfType").textContent=d.document_type;$("pdfPages").textContent=d.text_layer_pages+"/"+d.page_count;$("pdfCount").textContent=d.fields.length;
 $("pdfHash").textContent="SHA-256: "+d.source_sha256;$("pdfWarnings").textContent=(d.warnings||[]).join(" | ")||"Tidak ada peringatan pembacaan halaman.";
 for(const r of [...d.metadata,...d.fields]){const tr=document.createElement("tr");for(const value of [r.field_supported||r.metadata_field,r.raw_value,r.page_or_section,r.verbatim_value]){const td=document.createElement("td");td.textContent=value??"";tr.append(td)}$("pdfRows").append(tr)}
 $("pdfResult").hidden=false;$("pdfSave").hidden=true;
 $("pdfStatus").textContent=d.persisted?"Hasil ekstraksi tersimpan — bukan persetujuan Technical.":"Pratinjau selesai. Belum disimpan dan bukan persetujuan Technical.";
}
async function pdfRequest(path,file){
 const res=await fetch(root+path,{method:"POST",headers:{"Authorization":"Bearer "+token,"Content-Type":"application/pdf"},body:file,cache:"no-store"});
 if(!res.ok){const err=await res.json().catch(()=>({}));throw Error(typeof err.detail==="string"?err.detail:"HTTP "+res.status)}
 return res.json();
}
function pdfBusy(b){for(const id of ["pdfRun","pdfFile","pdfSave","pdfHistoryRefresh"])$(id).disabled=b}
$("pdfFile").onchange=()=>{currentPDF=null;syncLink();pdfSnapshot=null;savedPDF=null;resetLink();$("pdfSave").hidden=true;$("pdfResult").hidden=true;$("pdfRows").replaceChildren();$("pdfStatus").textContent=""};
$("pdfRun").onclick=async()=>{
 const file=$("pdfFile").files[0];currentPDF=null;syncLink();pdfSnapshot=null;savedPDF=null;resetLink();$("pdfSave").hidden=true;$("pdfResult").hidden=true;
 if(!file||!file.name.toLowerCase().endsWith(".pdf")||file.size>5*1024*1024){$("pdfStatus").textContent="Pilih PDF maksimal 5 MiB.";return}
 pdfBusy(true);$("pdfStatus").textContent="Memproses PDF...";
 try{const d=await pdfRequest("pdf-preview?filename="+encodeURIComponent(file.name),file);displayPDF(d);pdfSnapshot={file,hash:d.source_sha256};$("pdfSave").hidden=false}
 catch(e){$("pdfStatus").textContent=e.message}finally{pdfBusy(false)}
};
$("pdfSave").onclick=async()=>{
 if(!pdfSnapshot)return;const {file,hash}=pdfSnapshot;
 pdfBusy(true);try{const d=await pdfRequest("pdf-save?filename="+encodeURIComponent(file.name)+"&source_hash="+encodeURIComponent(hash),file);displayPDF(d.result);pdfSnapshot=null;$("pdfStatus").textContent=d.created?"Hasil ekstraksi tersimpan dan diaudit.":"Dokumen sudah tersimpan; tidak dibuat duplikat.";await loadPDFHistory()}
 catch(e){$("pdfStatus").textContent=e.message}finally{pdfBusy(false)}
};
async function loadPDFHistory(){
 const entries=await api(root+"pdf-history"), el=$("pdfHistory");el.replaceChildren();
 if(!entries.length){el.textContent="Belum ada hasil ekstraksi PDF tersimpan.";return}
 for(const item of entries){const p=document.createElement("p"),b=document.createElement("button");b.textContent=item.document_type+" • "+item.source_file_name+" • "+new Date(item.recorded_at).toLocaleString("id-ID",{timeZone:"Asia/Jakarta"});
 b.onclick=async()=>{if($("pdfRun").disabled)return;pdfBusy(true);try{pdfSnapshot=null;displayPDF(await api(root+"pdf-history/"+encodeURIComponent(item.source_sha256)))}catch(e){$("pdfStatus").textContent=e.message}finally{pdfBusy(false)}};p.append(b);el.append(p)}
}
$("pdfHistoryRefresh").onclick=async()=>{pdfBusy(true);try{await loadPDFHistory()}catch(e){$("pdfStatus").textContent=e.message}finally{pdfBusy(false)}};

function resetLink(){$("linkRows").replaceChildren();$("linkStatus").textContent=""}
function updateLinkProducts(){
 const select=$("linkProduct");select.replaceChildren(new Option("Pilih produk",""));
 if(!dataset?.owner_review?.recorded_in_erp)return;
 for(const r of dataset.rows)if(r.review_status==="OWNER_REVIEWED")select.add(new Option(r.product_code+" — "+r.product_name,r.product_code))
}
$("linkDate").value=new Intl.DateTimeFormat("en-CA",{timeZone:"Asia/Jakarta",year:"numeric",month:"2-digit",day:"2-digit"}).format(new Date());
$("linkProduct").onchange=resetLink;$("linkDate").onchange=resetLink;
$("linkRun").onclick=async()=>{
 resetLink();
 if(!savedPDF||!dataset?.owner_review?.recorded_in_erp||!$("linkProduct").value||!$("linkDate").value){
 $("linkStatus").textContent="Buka katalog tersimpan, simpan atau buka ekstraksi PDF, pilih produk dan tanggal acuan.";return}
 const body={source_sha256:savedPDF.source_sha256,catalog_sha256:dataset.source_sha256,product_code:$("linkProduct").value,as_of_date:$("linkDate").value};
 $("linkRun").disabled=true;try{
 const d=await api(root+"catalog-link-check",body);
 if(savedPDF?.source_sha256!==body.source_sha256||dataset?.source_sha256!==body.catalog_sha256||$("linkProduct").value!==body.product_code||$("linkDate").value!==body.as_of_date)return;
 $("linkStatus").textContent="Pemeriksaan kode: "+d.identity_check+" • Identitas supplier belum diverifikasi. Hasil tidak disimpan.";
 for(const r of d.findings){const tr=document.createElement("tr");for(const v of [r.field,r.page,r.finding,r.reason]){const td=document.createElement("td");td.textContent=v??"";tr.append(td)}$("linkRows").append(tr)}
 }catch(e){$("linkStatus").textContent=e.message}finally{$("linkRun").disabled=false}
};

$("linkDate").value=new Intl.DateTimeFormat("en-CA",{timeZone:"Asia/Jakarta",year:"numeric",month:"2-digit",day:"2-digit"}).format(new Date());
$("linkRun").onclick=async()=>{if(!currentPDF?.persisted||!dataset?.owner_review?.recorded_in_erp||!$("linkDate").value)return;
 const payload={source_sha256:currentPDF.source_sha256,catalog_sha256:dataset.source_sha256,product_code:$("linkProduct").value,as_of_date:$("linkDate").value};
 $("linkRun").disabled=true;try{const d=await api(root+"catalog-link-check",payload);if(currentPDF?.source_sha256!==payload.source_sha256||dataset?.source_sha256!==payload.catalog_sha256||$("linkProduct").value!==payload.product_code)return;$("linkResults").textContent=["Kode: "+d.identity_check,"Produk: "+d.product_name,"Identitas supplier belum diverifikasi.",...d.findings.map(f=>f.field+" | "+f.page+" | "+f.finding+" | "+f.reason)].join("\\n")}catch(e){$("linkResults").textContent=e.message}finally{$("linkRun").disabled=false}};
$("linkProduct").onchange=()=>{$("linkResults").textContent=""};
$("linkDate").onchange=()=>{$("linkResults").textContent=""};
</script></body></html>"""
