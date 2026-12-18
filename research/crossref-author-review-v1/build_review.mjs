import fs from "node:fs/promises";
import assert from "node:assert/strict";
import {FileBlob, SpreadsheetFile, Workbook} from "@oai/artifact-tool";

const root = new URL("./", import.meta.url);
const d = JSON.parse(await fs.readFile(new URL("review_data.json", root), "utf8"));
const wb = Workbook.create({defaultFont: "Helvetica Neue"});
const summary = wb.worksheets.add("Summary");
summary.showGridLines = false;
summary.getRange("A1:A15").format.columnWidth = 2;
summary.getRange("B2").values = [["Crossref author adjudication"]];
summary.getRange("B2").format.font = {name:"Helvetica Neue", size:14, bold:true, color:"#17354D"};
summary.getRange("B2:D2").format.borders = {bottom:{style:"thin",color:"#BECDD8"}};
summary.getRange("B3").values = [["Summary"]];
summary.getRange("B5:D12").values = [
  ["Review scope", "Pairs", "What reviewers should check"],
  ["Total unresolved pairs", d.queue.length, "All entries are awaiting author adjudication."],
  ["Priority pairs", d.priority_count, "A07, C-A14-1, A25 through A28, and A29."],
  ["Publisher verification",d.counts["Publisher verification"],"Locate a publisher or repository version statement or establish the publication role."],
  ["Version verification",d.counts["Version verification"],"Compare manuscript revision history, file roles and article scope."],
  ["Supplement verification",d.counts["Supplement verification"],"Inspect deposited files for manuscript versus ancillary material."],
  ["Competing-claimant review",d.counts["Competing-claimant review"],"Review linked DOI variants and separate claimant records together."],
  ["Counting rule",null,"Review needs overlap. Counts use candidate pairs, so the four categories do not sum to 25."],
];
summary.getRange("B5:D12").format.wrapText = true;
summary.getRange("B5:D12").format.rowHeight = 30;
summary.getRange("B5:D5").format.fill = "#E5EDF4";
summary.getRange("B5:D5").format.font.bold = true;
summary.getRange("B5:B12").format.columnWidthPx = 185;
summary.getRange("C5:C12").format.columnWidthPx = 62;
summary.getRange("D5:D12").format.columnWidthPx = 445;
summary.getRange("C6:C11").setNumberFormat("0");

function addTable(name, id, headers, values, widths, height) {
  const sheet = wb.worksheets.add(name);
  const tableRange = sheet.getRangeByIndexes(0,0,values.length+1,headers.length);
  tableRange.values = [headers,...values];
  tableRange.format.font = {name:"Helvetica Neue",size:10};
  tableRange.format.verticalAlignment = "center";
  tableRange.format.wrapText = true;
  tableRange.format.rowHeight = height;
  const header = sheet.getRangeByIndexes(0,0,1,headers.length);
  header.format = {fill:"#E5EDF4",font:{name:"Helvetica Neue",bold:true,color:"#17354D",size:10},
                   horizontalAlignment:"center",verticalAlignment:"center",wrapText:true,rowHeight:29};
  widths.forEach((width,i) => {
    sheet.getRangeByIndexes(0,i,values.length+1,1).format.columnWidthPx=width;
  });
  const t=sheet.tables.add(tableRange.address.split("!").at(-1),true,id);
  t.style="TableStyleLight9";
  t.showFilterButton=true;
  sheet.freezePanes.freezeRows(1);
  return sheet;
}

const queue = addTable("Review queue","AdjudicationQueue",[
    "Candidate ID","Priority","Case ID","Review needed","Specific unresolved question",
    "Reviewer 1 decision","Reviewer 2 decision","Final adjudication","Adjudication rationale",
    "First DOI record","Second DOI record",
],d.queue.map(r => [r.id,r.priority?"Priority":"",r.case,r.flags.join(", "),r.question,null,null,null,null,r.preprint,r.publication]),
   [104,75,90,205,400,170,170,170,345,255,240],60);
const decisions=["Confirmed same work","Confirmed different works","Unresolved"];
for (const column of ["F","G","H"]) {
  queue.getRange(`${column}2:${column}26`).dataValidation={rule:{type:"list",values:decisions}};
}
queue.getRange("F2:I26").format.fill="#FFF8E8";
const recordSheet=addTable("DOI records","ReviewDOIRecords",[
  "Candidate ID","Record role","DOI","Title","Authors","Posted or publication date","Date field",
  "Other dates and fields","Publisher","Venue or repository label","Record type","Landing URL","Capture UTC","HTTP status",
],d.records.map(r=>[
  r.candidate,r.role,r.doi,r.title,r.authors,r.date,r.date_field,
  Object.entries(r.other_dates).filter(([k])=>k!==r.date_field).map(([k,v])=>`${k} ${v}`).join("\n"),
  r.publisher,r.venue,r.work_type,r.landing_url,r.capture_date,r.capture_status,
]),[105,90,255,390,295,130,110,204,220,245,122,282,170,78],74);

addTable("Source links","ReviewSourceLinks",[
  "Candidate ID","Record or context","Source role","URL","Recorded UTC","Evidence note",
],d.links.map(r=>[r.candidate,r.role,r.kind,r.url,r.observed,r.note]),[105,155,252,388,180,380],49);
wb.worksheets.setActiveWorksheet("Review queue");
const path=new URL("outputs/crossref-author-review-v1/crossref_unresolved_author_review.xlsx",root);
const output=await SpreadsheetFile.exportXlsx(wb);
await output.save(path.pathname);
const saved=await SpreadsheetFile.importXlsx(await FileBlob.load(path.pathname));
assert.equal(saved.worksheets.getItem("Review queue").getRange("A2:A26").values.filter(([v])=>v).length,25);
assert.equal(saved.worksheets.getItem("Review queue").getRange("B2:B26").values.filter(([v])=>v==="Priority").length,7);
assert(saved.worksheets.getItem("Review queue").getRange("F2:I26").values.flat().every(v=>v===null||v===""));
assert.equal(saved.worksheets.getItem("DOI records").getRange("A2:A51").values.filter(([v])=>v).length,50);
assert.equal(saved.worksheets.getItem("Source links").getRange(`A2:A${d.links.length+1}`).values.filter(([v])=>v).length,d.links.length);
const preview=await wb.render({sheetName:recordSheet.name,range:"A1:G5",scale:.8,format:"png"});
await fs.writeFile(new URL("review_preview.png",root),new Uint8Array(await preview.arrayBuffer()));
console.log("Saved and reopened: 25 pairs, 7 priority rows, 50 DOI rows, all adjudication cells blank.");
