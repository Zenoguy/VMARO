import fs from "node:fs/promises";
import assert from "node:assert/strict";
import {FileBlob, SpreadsheetFile, Workbook} from "@oai/artifact-tool";

const root=new URL("./",import.meta.url);
const data=JSON.parse(await fs.readFile(new URL("outputs/workbook_data.json",root),"utf8"));
const wb=Workbook.create({defaultFont:"Helvetica Neue"});
function table(name,tableName,headers,rows,widths,height) {
  const s=wb.worksheets.add(name);
  const area=s.getRangeByIndexes(0,0,rows.length+1,headers.length);
  area.values=[headers,...rows];
  area.format.font={name:"Helvetica Neue",size:10};
  area.format.verticalAlignment="center";
  area.format.wrapText=true;
  area.format.rowHeight=height;
  const header=s.getRangeByIndexes(0,0,1,headers.length);
  header.format={fill:"#E6EDF6",font:{name:"Helvetica Neue",bold:true,color:"#18354B",size:10},
                 horizontalAlignment:"center",verticalAlignment:"center",wrapText:true,rowHeight:31};
  widths.forEach((width,i)=>s.getRangeByIndexes(0,i,rows.length+1,1).format.columnWidthPx=width);
  const t=s.tables.add(area.address.split("!").at(-1),true,tableName);
  t.style="TableStyleLight9";
  t.showFilterButton=true;
  s.freezePanes.freezeRows(1);
  return s;
}
const r=data.candidates;
const queue=table("Review queue","RoundTwoReview",[
 "Candidate ID","Case / sequence","Discovery status","Specific review question","Reviewer 1 decision","Reviewer 2 decision",
 "Final adjudication","Adjudication rationale","Preprint DOI","Publication DOI"
],r.map(v=>[v.candidate_id,v.case_id,v.lead_class,v.observation,null,null,null,null,v.preprint_doi,v.publication_doi]),
[101,145,155,380,168,168,168,350,250,240],64);
for(const column of ["E","F","G"]){
  queue.getRange(`${column}2:${column}${r.length+1}`).dataValidation=
    {rule:{type:"list",values:["Confirmed same work","Confirmed different works","Unresolved"]}};
}
queue.getRange(`E2:H${r.length+1}`).format.fill="#FFF8E8";

table("DOI records","RoundTwoRecords",[
 "Candidate ID","Role","DOI","Provisional work ID","Title","Authors","Posted / publication date","Date field","Publisher",
 "Venue / repository","Record type","Landing URL","Captured UTC","Capture status"
],r.flatMap(v=>["preprint","publication"].map(role=>[
 v.candidate_id,role,v[role+"_doi"],v[role+"_provisional_work"],v[role+"_title"],v[role+"_authors"],
 v[role+"_date"],v[role+"_date_field"],v[role+"_publisher"],v[role+"_venue"],v[role+"_type"],
 v[role+"_landing_url"],v[role+"_capture_retrieved_utc"],v[role+"_capture_http_status"]
])),[101,89,255,104,385,440,132,120,220,265,126,275,180,92],68);
const evidence=table("Independent evidence","RoundTwoEvidence",[
 "Candidate ID","Discipline","Discovery status","Primary source URL","Second source URL","Evidence or review question",
 "Notes recorded UTC","Source capture IDs","Relationship status","Preprint Crossref relations","Publication Crossref relations",
],r.map(v=>{
 const e=data.evidence.find(x=>x.candidate_id===v.candidate_id);
 return [v.candidate_id,v.discipline,v.lead_class,v.independent_source,v.secondary_source,v.observation,e.recorded_utc,
         e.source_captures.map(x=>x.id).join(", "),v.candidate_relation,v.preprint_crossref_relation,v.publication_crossref_relation];
}),[101,146,158,275,275,400,174,208,228,280,280],65);

const guide=wb.worksheets.add("Review guide");
guide.showGridLines=false;
guide.getRange("A1:A10").format.columnWidth=2;
guide.getRange("B2").values=[["Crossref Round 2 author review"]];
guide.getRange("B2").format.font={name:"Helvetica Neue",size:14,bold:true,color:"#18354B"};
guide.getRange("B2:C2").format.borders={bottom:{style:"thin",color:"#BCCCDA"}};
guide.getRange("B3").values=[["Review guide"]];
guide.getRange("B5:C10").values=[
 ["Step","Review instruction"],
 ["Independent work","Each reviewer uses a separate copy. Reviewers record a decision and rationale before comparing votes."],
 ["Evidence","Use the independent evidence tab to locate official manuscript or publication pages. Crossref and OpenAlex links are discovery leads."],
 ["Version groups","Review all rows sharing a case or provisional work ID together. A shared ID is a hypothesis awaiting review."],
 ["Final adjudication","Preserve each initial vote. Enter the agreed label, evidence URL, its access date and the rationale. Leave uncertainty as Unresolved."],
 ["Evaluation scope","Record supplementary or ancillary objects explicitly in the rationale. They stay separate from ordinary hard-negative controls."],
];
guide.getRange("B5:C10").format.rowHeight=32;
guide.getRange("B5:C10").format.wrapText=true;
guide.getRange("B5:B10").format.columnWidthPx=147;
guide.getRange("C5:C10").format.columnWidthPx=646;
guide.getRange("B5:C5").format.fill="#E6EDF6";
guide.getRange("B5:C5").format.font.bold=true;
wb.worksheets.setActiveWorksheet(queue.name);
const out=new URL("outputs/crossref-expansion-round2/crossref_round2_author_review.xlsx",root);
const result=await SpreadsheetFile.exportXlsx(wb);
await result.save(out.pathname);
const saved=await SpreadsheetFile.importXlsx(await FileBlob.load(out.pathname));
const sr=saved.worksheets.getItem("Review queue");
assert.equal(sr.getRange(`A2:A${r.length+1}`).values.filter(([v])=>v).length,r.length);
assert(sr.getRange(`E2:H${r.length+1}`).values.flat().every(v=>v===null||v===""));
assert.equal(saved.worksheets.getItem("DOI records").getRange(`A2:A${2*r.length+1}`).values.filter(([v])=>v).length,2*r.length);
assert.equal(saved.worksheets.getItem("Independent evidence").getRange(`A2:A${r.length+1}`).values.filter(([v])=>v).length,r.length);
const preview=await wb.render({sheetName:evidence.name,range:"A1:F6",scale:.72,format:"png"});
await fs.writeFile(new URL("outputs/review_preview.png",root),new Uint8Array(await preview.arrayBuffer()));
console.log("Verified "+r.length+" review rows, twice as many DOI rows, and blank author decisions and rationale.");
