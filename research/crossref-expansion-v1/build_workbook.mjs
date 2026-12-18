import fs from "node:fs/promises";
import assert from "node:assert/strict";
import {FileBlob,SpreadsheetFile,Workbook} from "@oai/artifact-tool";

const root=new URL("./",import.meta.url);
const out=new URL("outputs/",root);
const source=JSON.parse(await fs.readFile(new URL("workbook_data.json",out),"utf8"));
const workbook=Workbook.create({defaultFont:"Helvetica Neue"});

function sheetTable(name,tableName,headers,rows,widths,rowHeight=31) {
  const sheet=workbook.worksheets.add(name);
  const area=sheet.getRangeByIndexes(0,0,rows.length+1,headers.length);
  area.values=[headers,...rows];
  area.format.font={name:"Helvetica Neue",size:10};
  area.format.verticalAlignment="center";
  area.format.wrapText=true;
  area.format.rowHeight=rowHeight;
  const header=sheet.getRangeByIndexes(0,0,1,headers.length);
  header.format={fill:"#E5EDF4",font:{name:"Helvetica Neue",bold:true,color:"#17354D",size:10},
                 horizontalAlignment:"center",verticalAlignment:"center",wrapText:true,rowHeight:31};
  widths.forEach((width,i)=>{sheet.getRangeByIndexes(0,i,rows.length+1,1).format.columnWidthPx=width;});
  sheet.freezePanes.freezeRows(1);
  const table=sheet.tables.add(area.address.split("!").at(-1),true,tableName);
  table.style="TableStyleLight9";
  table.showFilterButton=true;
  return sheet;
}

const active=source.candidates.filter(r=>r.screen_status!=="Excluded");
const guide=workbook.worksheets.add("Review guide");
guide.showGridLines=false;
guide.getRange("B2").values=[["Crossref candidate adjudication"]];
guide.getRange("B2").format.font={name:"Helvetica Neue",size:14,bold:true,color:"#17354D"};
guide.getRange("B2:C2").format.borders={bottom:{style:"thin",color:"#AFC4D4"}};
guide.getRange("B3").values=[["Review guide"]];
guide.getRange("B5:C11").values=[
  ["Step","How to record a decision"],
  ["Independent review","Reviewers complete separate copies before reconciling. Leave undecided cases blank or mark Ambiguous/unresolved."],
  ["Evidence","Use repository, publisher or proceedings evidence. Open the metadata and evidence sources for the matching candidate ID."],
  ["Scope","A = relation scan, B = repository pilot, C = added claimant, D = hard negative."],
  ["Case and block","Use the case ID to review all claimants. Shared dependency blocks indicate records or works reused across comparisons."],
  ["Resolution","Preserve both initial decisions. Record disagreements and the final rationale in the resolution fields."],
  ["Release","The evidence assessment is preliminary. Author approval is required before running VMARO."],
];
guide.getRange("A1:A11").format.columnWidth=2;
guide.getRange("B5:B11").format.columnWidthPx=148;
guide.getRange("C5:C11").format.columnWidthPx=585;
guide.getRange("B5:C11").format.wrapText=true;
guide.getRange("B5:C11").format.rowHeight=29;
guide.getRange("B5:C5").format.fill="#E5EDF4";
guide.getRange("B5:C5").format.font.bold=true;

const review=sheetTable("Author review","AuthorReview",[
  "Candidate ID","Case ID","Dependency block","Preprint DOI","Publication DOI",
  "Reviewer 1 name","Reviewer 1 label","Reviewer 1 confidence","Reviewer 1 rationale / URL",
  "Reviewer 2 name","Reviewer 2 label","Reviewer 2 confidence","Reviewer 2 rationale / URL",
  "Final label","Resolution / disagreement","Approver / date",
],active.map(r=>[r.candidate_id,r.case_id,r.dependency_block,r.preprint_doi,r.publication_doi,...Array(11).fill(null)]),
[95,80,105,240,230,110,170,114,275,110,170,114,275,175,275,135],31);
const labels=["Confirmed same work","Confirmed different works","Ambiguous/unresolved"];
for (const col of ["G","K","N"]) {
  review.getRange(`${col}2:${col}${active.length+1}`).dataValidation={rule:{type:"list",values:labels}};
}
for (const col of ["H","L"]) {
  review.getRange(`${col}2:${col}${active.length+1}`).dataValidation={rule:{type:"list",values:["High","Medium","Low"]}};
}
review.getRange(`F2:P${active.length+1}`).format.fill="#FFF9EA";
const candidate=sheetTable("Candidates","CandidateData",[
  "Candidate ID","Frame","Case ID","Screening","Evidence assessment","Confidence","Preprint title",
  "Publication title","Preprint DOI","Publication DOI","Relation capture","Metadata gaps","Review note",
],source.candidates.map(r=>[
  r.candidate_id,r.category,r.case_id,r.screen_status,r.evidence_label,r.evidence_confidence,
  r.preprint_title,r.publication_title,r.preprint_doi,r.publication_doi,r.metadata_status,r.incomplete_fields,r.review_note,
]),[94,63,75,114,162,96,280,280,235,230,235,168,330],50);
sheetTable("Public evidence","PublicEvidence",[
  "Candidate ID","Assessment","Confidence","Evidence method","Source URL","Additional URL","Observed evidence","Recorded UTC",
],source.evidence.map(e=>[
  e.candidate_id,e.label,e.confidence,e.method,e.source_url,e.additional_url,e.observation,e.recorded_utc,
]),[94,160,90,220,300,300,425,175],52);
workbook.worksheets.setActiveWorksheet(guide.name);
const sub=new URL("crossref-expansion-v1/",out);
await fs.mkdir(sub,{recursive:true});
const path=new URL("crossref_author_adjudication.xlsx",sub);
const file=await SpreadsheetFile.exportXlsx(workbook);
await file.save(path.pathname);
const saved=await SpreadsheetFile.importXlsx(await FileBlob.load(path.pathname));
const confirmed=saved.worksheets.getItem("Author review");
assert.equal(confirmed.getRange("A2:A46").values.filter(([v])=>v).length,45);
assert(confirmed.getRange("F2:P46").values.flat().every(v=>v===null||v===""));
assert.equal(saved.worksheets.getItem("Candidates").getRange("A2:A54").values.filter(([v])=>v).length,53);
assert.equal(saved.worksheets.getItem("Public evidence").getRange("A2:A21").values.filter(([v])=>v).length,20);
const preview=await workbook.render({sheetName:candidate.name,range:"A1:H8",scale:.85,format:"png"});
await fs.writeFile(new URL("workbook_preview.png",out),new Uint8Array(await preview.arrayBuffer()));
console.log("Reopened workbook and verified 45 review rows, 53 screened records, 20 evidence rows and blank author entries.");
