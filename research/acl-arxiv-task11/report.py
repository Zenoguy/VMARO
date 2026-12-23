"""Create the final report from verified evaluation outputs."""
import csv,json
from pathlib import Path
from xml.sax.saxutils import escape
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet,ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,Table,TableStyle,Image,PageBreak
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

R=Path(__file__).resolve().parent
def read(n):
    with (R/n).open(newline='',encoding='utf-8') as f:return list(csv.DictReader(f))
def f(x):return f'{float(x):.3f}'
def pct(x):return 'n/a' if x=='' else f'{float(x)*100:.1f}%'
def esc(x):return escape(str(x))
def main():
    counts={r['scope']:r for r in read('scope_counts.csv')}
    perf={(r['scope'],r['mode'],r['method'],r['protocol']):r for r in read('pair_metrics.csv')}
    caps={(r['scope'],r['mode'],r['method'],int(r['cap'])):r for r in read('cap_summary.csv')}
    paired={(r['scope'],r['method'],int(r['cap'])):r for r in read('paired_intake.csv')}
    unc={r['scope']:r for r in read('paired_work_uncertainty.csv')}
    st=read('order_stability.csv')
    groupnames={'original':'Original NAACL 2025','expanded':'Expansion','combined':'Combined','2023.acl-long':'ACL 2023','2024.emnlp-main':'EMNLP 2024','2024.naacl-long':'NAACL 2024'}
    modes=('venue_doi_only','both_dois')
    rv=lambda s,m:perf[s,m,'Revised VMARO','pooled']
    names=list(groupnames)
    orig,exp,comb=[rv(s,modes[0]) for s in names[:3]]
    e_both=rv('expanded',modes[1]);cc=rv('combined',modes[1])
    exp20=caps['expanded',modes[0],'Revised VMARO',20];exp20b=caps['expanded',modes[1],'Revised VMARO',20]
    combined20=caps['combined',modes[0],'Revised VMARO',20];combined20b=caps['combined',modes[1],'Revised VMARO',20]
    sections=[]
    def section(title,paras=(),tables=(),figs=()):sections.append((title,list(paras),list(tables),list(figs)))
    scope_table=[['Collection','Records','Works','Positive pairs','Cross-source pairs','Different-work pairs']]
    for s in names:
        c=counts[s];scope_table.append([groupnames[s],c['records'],c['works'],c['positives'],c['cross_source_pairs'],c['negatives']])
    section('1. Approved cohort and provenance',[
        f'The final expansion contains 25 same-work pairs and 11 singleton works. The combined pool has 111 records, 62 distinct works and 49 positive version pairs across four proceedings. This expands the original fixed collection by 25 positive pairs. All 12 held candidates, including EMNLP 2024.165, are excluded from every score.',
        'The recommendation CSV matched all 48 candidate IDs and every original field. The author separately reviewed NAACL 2024.317, .393 and .132 as same work and EMNLP 2024.165 as held. The complete reconciled 25/11/12 collection was then explicitly approved in chat on 20 December 2026. The remaining 44 decisions reflect collectively approved AI-assisted recommendations. No independent second human audit was documented.',
        'The original cohort remains the archived NAACL 2025 input with its original SHA-256. The expansion uses only original Task 10 captures from ACL 2023, EMNLP 2024 and NAACL 2024. No further candidate discovery was conducted. All 111 record identifiers and observed DOI roots are unique; original and expanded work IDs are disjoint. Across different work IDs the highest normalized title similarity is 0.655, and across cohorts it is 0.530. The Task 10 prior-dataset reserve was also screened. These checks establish identifier and title screen disjointness conditional on approved work identities.'
    ],[scope_table])
    ptab=[['Collection','DOI mode','TP','FP','FN','Precision','Recall','F1','95% recall interval']]
    for s in names:
        for m in modes:
            v=rv(s,m);ptab.append([groupnames[s],'Missing' if m==modes[0] else 'Distinct',v['tp'],v['fp'],v['fn'],pct(v['precision']),pct(v['recall']),pct(v['f1']),f"{pct(v['recall_low'])}–{pct(v['recall_high'])}"])
    section('2. Detection results',[
        f"With missing arXiv DOIs, the revised matcher recovered {exp['tp']}/25 expanded positives (recall {pct(exp['recall'])}), and {comb['tp']}/49 combined positives ({pct(comb['recall'])}). With distinct unlinked DOIs it recovered {e_both['tp']}/25 expanded and {cc['tp']}/49 combined positives. The original archived pair counts and cap summaries were reproduced exactly.",
        'Both conditions retain ACL DOI values. For missing DOI, the arXiv DOI is withheld from matcher input. For distinct unlinked DOI, each approved preprint retains its observed DataCite DOI and the publication retains its observed ACL DOI. No relationship edge, publication comment or adjudication label is used as a matching feature. The originally supplied author projection uses first author only. All matching was offline against pinned historical and revised implementations, with no threshold changes.',
        'TP, FP and FN below are cross-source pairs from pooled revised groups. Precision is undefined when there are zero predicted positives. Direct-pair and within-source diagnostics are retained in the bundle. Recall intervals are Wilson 95% intervals with one positive pair per approved work; they are descriptive for this selected cohort.'
    ],[ptab],['figure1_recall.png'])
    comp=[['Collection','Rule','Missing TP/FP/FN','Distinct TP/FP/FN']]
    for s in ('original','expanded','combined'):
        for method in ('Revised VMARO','Historical VMARO','DOI only','Title only','DOI + title/author'):
            vals=[perf[s,m,method,'direct'] for m in modes]
            comp.append([groupnames[s],method,*[' / '.join(v[k] for k in ('tp','fp','fn')) for v in vals]])
    utable=[['Collection','Positive works','Paired recall gain','95% work bootstrap','Exact paired p']]
    for s in names:
        u=unc[s];utable.append([groupnames[s],u['positive_works'],pct(u['paired_recall_difference']),f"{pct(u['bootstrap_low'])}–{pct(u['bootstrap_high'])}",f"{float(u['exact_paired_sign_p']):.3g}"])
    section('3. Comparators and uncertainty',[
        'The historical matcher, DOI-only, title-only and guarded DOI + title/author comparators use the exact archived rules and the same source metadata. The primary revised protocol also records direct evidence so chaining and within-source co-grouping can be examined. The complete cross-source negatives share works and are dependent; their quadratic count is not a sample size for uncertainty.',
        'Paired recall is calculated on the same positive works in the two DOI conditions. Ten thousand bootstrap replicates resample positive works within proceedings using seed 20261220, retaining both outcomes of each work. The exact paired sign test uses only discordant positive works and is descriptive under the evidence-conditioned selection. Bootstrap intervals quantify work-level resampling of the observed direct-pair outcomes. They do not estimate population-wide performance or recompute pool grouping; grouping is separately assessed with the original ordering perturbation.'
    ],[comp,utable])
    itab=[['Collection','Cap','Mean missing','Mean distinct','Gain','Redundant runs M/D']]
    for s in names[:3]:
        for cap in (5,10,20):
            a,b=[caps[s,m,'Revised VMARO',cap] for m in modes];p=paired[s,'Revised VMARO',cap]
            itab.append([groupnames[s],cap,f(a['mean_distinct']),f(b['mean_distinct']),f(p['mean_delta']),a['runs_redundancy']+'/'+b['runs_redundancy']])
    section('4. Capped intake',[
        f'At intake cap 20, the expanded pool delivers {f(exp20["mean_distinct"])} mean distinct works with missing arXiv DOI and {f(exp20b["mean_distinct"])} with distinct unlinked DOI. The corresponding combined values are {f(combined20["mean_distinct"])} and {f(combined20b["mean_distinct"])}.',
        'Each result uses 1,000 identical uniformly shuffled record orders, seeded 20261116. Deduplication precedes taking the first 5, 10 or 20 retained primary records. Distinct works are counted by frozen work ID. Redundant slots equal retained primary records minus distinct works. Underfilled prefixes are separately tracked, so a short result list is not counted as redundancy. Full trial distributions and raw intake and comparator baselines are included.',
        'The reported paired gain is missing-DOI mean distinct works minus distinct-unlinked-DOI mean distinct works. Figure 3 shows the empirical 2.5th to 97.5th percentiles of the per-permutation difference. These are conditional permutation ranges, not confidence intervals for scholarly populations.'
    ],[itab],['figure2_intake.png'])
    vtable=[['Venue','Cap','Mean missing','Mean distinct','Underfilled M/D']]
    for s in names[3:]:
        for cap in (5,10,20):
            a,b=[caps[s,m,'Revised VMARO',cap] for m in modes]
            vtable.append([groupnames[s],cap,f(a['mean_distinct']),f(b['mean_distinct']),a['runs_underfilled']+'/'+b['runs_underfilled']])
    sw=[['Collection','Missing patterns','Distinct patterns']]
    for s in names:
        xx={r['mode']:r for r in st if r['scope']==s}
        sw.append([groupnames[s],xx[modes[0]]['distinct_patterns'],xx[modes[1]]['distinct_patterns']])
    section('5. Venue-level intake and stability',[
        'Venue-specific cap summaries have smaller work pools. A cap may exceed all available retained groups, particularly at 20, and must be interpreted with the underfilled-run counts shown below. The combined and original pools contain more possible distinct works.',
        'Ordering stability used a separate set of 1,000 shuffles seeded 12345. A pattern is the complete set of record pairs co-grouped by the revised matcher, regardless of which representative was retained.'
    ],[vtable,sw],['figure3_paired_intake.png'])
    section('6. Interpretation, limitations and reproducibility',[
        'The study supplies new evidence across three additional proceedings and 25 newly approved same-work version pairs. Its primary inference concerns the observed DOI-condition dependence of the shipped matching implementation. It does not establish an effect of DOI absence on the overall discovery or retrieval process.',
        'The two missing-DOI false negatives in the combined pool have distinguishable causes. EMNLP 2024.483 (arXiv 2407.15814) has identical titles but first-author family names Belem and Belém; the pinned author parser retains accents, and exact family-name agreement fails. NAACL 2025.10 (arXiv 2410.10332) differs because the ACL title begins with What the #?*! while the preprint title omits that phrase. The pinned exact-title rule fails. All approved pairs with distinct unlinked DOIs are vetoed by the DOI compatibility rule. No cross-source or within-source false positives occurred for the revised matcher in these replays.',
        'The frame is proceedings-stratified and deterministic but selection requires an indexed OpenAlex arXiv root, available ACL/arXiv and registry evidence, matching titles, compatible author lists and sufficient metadata. These criteria favor easily discoverable versions and may inflate exact-title or author-based matching results. Non-English titles, changed titles, older identifiers, withdrawals and unindexed preprints were not exhaustively sampled. The 11 singleton records are distinct works in the approved pool; their global absence from arXiv is unestablished. No universal absence of external DOI relationships is assumed.',
        'The 12 held cases represent excluded uncertainty, including one explicit cross-registry relation and the ambiguous EMNLP 2024.165 version chain. The positive labels reflect AI-assisted recommendation and author approval. Four cases received author review, but the remaining cases were not separately independently adjudicated. Publication and preprint metadata may change. No new candidate discovery or live production matching was performed.',
        'The bundle includes frozen input CSVs, the approval record, complete adjudication ledger, disjointness screen, original evidence ZIP, archived original results, pinned source copies, execution scripts, pair predictions, group assignments, per-trial outputs, interval tables, vector and raster figures and environment versions. Verify SHA256SUMS before running. The original archived evaluation is rechecked against fresh original results. To repeat from the extracted bundle, run the commands in README.md.'
    ])
    # Markdown and PDF share the same sections and tables.
    md=['# Final ACL/arXiv expanded evaluation','Task 11 | VMARO research evaluation | 20 December 2026','',f'**Approved sample:** 25 additional positive pairs, 11 singleton works, 12 held. **Combined:** 49 positive pairs.','']
    for title,paras,tables,figs in sections:
        md.append('## '+title)
        for p in paras:md.extend(['',p])
        for t in tables:
            md.extend(['','| '+' | '.join(map(str,t[0]))+' |','| '+' | '.join(['---']*len(t[0]))+' |'])
            md.extend('| '+' | '.join(map(str,r))+' |' for r in t[1:])
        for fig in figs:md.extend(['',f'![{fig.replace("_"," ").split(".")[0]}]({fig})'])
        md.append('')
    (R/'FINAL_REPORT.md').write_text('\n'.join(md))
    regular=Path('/usr/share/fonts/liberation/LiberationSans-Regular.ttf')
    bold=Path('/usr/share/fonts/liberation/LiberationSans-Bold.ttf')
    font, font_bold='Helvetica','Helvetica-Bold'
    if regular.exists() and bold.exists():
        pdfmetrics.registerFont(TTFont('ReportSans',str(regular)))
        pdfmetrics.registerFont(TTFont('ReportSansBold',str(bold)))
        font,font_bold='ReportSans','ReportSansBold'
    styles=getSampleStyleSheet()
    styles.add(ParagraphStyle(name='ReportTitle',fontName=font_bold,fontSize=20,leading=24,textColor=colors.HexColor('#17394B'),spaceAfter=8))
    styles.add(ParagraphStyle(name='ReportSub',fontName=font,fontSize=10,leading=13,textColor=colors.HexColor('#626C72'),spaceAfter=14))
    styles.add(ParagraphStyle(name='ReportHeading',fontName=font_bold,fontSize=14,leading=17,textColor=colors.HexColor('#17394B'),spaceAfter=8))
    styles.add(ParagraphStyle(name='ReportBody',fontName=font,fontSize=9.3,leading=13,spaceAfter=8))
    styles.add(ParagraphStyle(name='TableBody',fontName=font,fontSize=7.4,leading=9.3))
    styles.add(ParagraphStyle(name='TableHead',fontName=font_bold,fontSize=7.2,leading=9.2,textColor=colors.white))
    story=[]
    def paragraph(p,sty='ReportBody'):return Paragraph(esc(p).replace('–','-').replace('—','-'),styles[sty])
    for i,(title,paras,tables,figs) in enumerate(sections):
        if i:story.append(PageBreak())
        if not i:
            story.extend([paragraph('Final ACL/arXiv expanded evaluation','ReportTitle'),paragraph('Task 11 | VMARO research evaluation | 20 December 2026','ReportSub')])
        story.append(paragraph(title,'ReportHeading'))
        for p in paras:story.append(paragraph(p))
        for t in tables:
            table_data=[[paragraph(x,'TableHead' if idx==0 else 'TableBody') for x in row] for idx,row in enumerate(t)]
            total=505; n=len(t[0]);first=110 if n<=6 else 83; widths=[first]+[(total-first)/(n-1)]*(n-1)
            tbl=Table(table_data,colWidths=widths,repeatRows=1,hAlign='LEFT')
            tbl.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#17394B')),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.HexColor('#F1F5F7'),colors.white]),('VALIGN',(0,0),(-1,-1),'TOP'),('TOPPADDING',(0,0),(-1,-1),4),('BOTTOMPADDING',(0,0),(-1,-1),4),('LEFTPADDING',(0,0),(-1,-1),4),('RIGHTPADDING',(0,0),(-1,-1),4)]))
            story.extend([tbl,Spacer(1,10)])
        for fig in figs:
            from PIL import Image as PILImage
            with PILImage.open(R/fig) as source:
                width,height=source.size
            story.append(Image(str(R/fig),width=475,height=475*height/width))
    def footer(canvas,doc):
        canvas.setStrokeColor(colors.HexColor('#CBD5DB'));canvas.line(43,38,A4[0]-43,38)
        canvas.setFont(font,8);canvas.setFillColor(colors.HexColor('#54636B'));canvas.drawString(43,24,'VMARO | Task 11 | Approved evidence-conditioned evaluation');canvas.drawRightString(A4[0]-43,24,str(doc.page))
    pdf=SimpleDocTemplate(str(R/'FINAL_REPORT.pdf'),pagesize=A4,rightMargin=44,leftMargin=44,topMargin=40,bottomMargin=48,title='VMARO: Final ACL/arXiv expanded evaluation',author='VMARO research evaluation')
    pdf.build(story,onFirstPage=footer,onLaterPages=footer)
    print('Report rendered')
if __name__=='__main__':main()
