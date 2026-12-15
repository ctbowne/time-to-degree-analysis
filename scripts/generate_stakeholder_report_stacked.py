# Step 8: Generate the stakeholder PDF from the current notebook results.
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image, PageBreak
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.utils import ImageReader
from pathlib import Path
from xml.sax.saxutils import escape

REPORT_DIR = Path(globals().get('PROJECT_ROOT', Path.cwd())) / 'reports'
REPORT_DIR.mkdir(parents=True, exist_ok=True)
REPORT_PATH = REPORT_DIR / 'synthetic_completion_report.pdf'
# Letter page, 54-point margins and 6-point frame padding on each side.
FRAME_WIDTH = letter[0] - 2 * 54 - 12

def chart_path(filename, subfolder):
    candidates = [OUTPUT_DIR / subfolder / filename, OUTPUT_DIR / filename]
    for candidate in candidates:
        if candidate.is_file():
            return candidate
    raise FileNotFoundError(f'Chart not found: {candidates}. Run the chart cells first.')

def scaled_image(path, max_width, max_height):
    w, h = ImageReader(str(path)).getSize()
    scale = min(max_width / w, max_height / h)
    # Explicit constructor dimensions also set the flowable layout size.
    return Image(str(path), width=w * scale, height=h * scale, hAlign='CENTER')

navy = colors.HexColor('#18354A')
teal = colors.HexColor('#176B72')
styles = getSampleStyleSheet()
styles.add(ParagraphStyle(name='ReportTitle', fontName='Helvetica-Bold', fontSize=27, leading=31, textColor=navy, spaceAfter=16))
styles.add(ParagraphStyle(name='Section', fontName='Helvetica-Bold', fontSize=19, leading=23, textColor=navy, spaceAfter=12))
styles.add(ParagraphStyle(name='BodyReport', fontSize=10.5, leading=15, spaceAfter=10, textColor=navy))
styles.add(ParagraphStyle(name='SmallReport', fontSize=8.5, leading=11, spaceAfter=7, textColor=navy))
styles.add(ParagraphStyle(name='Kicker', fontName='Helvetica-Bold', fontSize=10, leading=13, textColor=teal, spaceAfter=12))
story = []
def p(text, style='BodyReport'):
    story.append(Paragraph(text, styles[style]))
def table(rows, widths, size=9):
    cell_style = ParagraphStyle('TableCell', fontName='Helvetica', fontSize=size, leading=size+3, textColor=navy)
    header_style = ParagraphStyle('TableHeader', parent=cell_style, fontName='Helvetica-Bold', textColor=colors.white)
    wrapped = [[Paragraph(escape(str(v)), header_style if i == 0 else cell_style) for v in row] for i, row in enumerate(rows)]
    t = Table(wrapped, colWidths=[w * min(1, FRAME_WIDTH / sum(widths)) for w in widths], repeatRows=1, hAlign='LEFT')
    t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),navy),('TEXTCOLOR',(0,0),(-1,0),colors.white),('FONTNAME',(0,0),(-1,0),'Helvetica-Bold'),('FONTSIZE',(0,0),(-1,-1),size),('LEADING',(0,0),(-1,-1),size+3),('VALIGN',(0,0),(-1,-1),'MIDDLE'),('TOPPADDING',(0,0),(-1,-1),6),('BOTTOMPADDING',(0,0),(-1,-1),6),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.HexColor('#EFF4F5'),colors.white]),('ALIGN',(1,1),(-1,-1),'RIGHT')]))
    story.extend([t, Spacer(1,12)])
def page(title, kicker):
    story.append(PageBreak()); p(kicker,'Kicker'); p(title,'Section')
def picture(path, width):
    story.append(scaled_image(path, min(width, FRAME_WIDTH), 300))
def label(degree):
    return "Master's" if degree=='Masters' else degree
def selected(degree, season):
    if pairwise.empty: return pairwise
    return pairwise.loc[(pairwise.Degree==degree)&(pairwise.Season==season)]
def sig_pairs(degree, season):
    a=selected(degree,season)
    return a if a.empty else a.loc[a.Significant_after_Holm]
def fmt(v): return f'{v:.4f}' if pd.notna(v) else 'NA'

p('PUBLIC PORTFOLIO / SYNTHETIC DATA','Kicker')
p('Degree completion patterns<br/>2020-2024','ReportTitle')
p('Executive summary','Section')
p(f'This demonstration examines {len(df):,} fictional completions across two degree categories and 15 academic terms. Comparisons are made within the same season across five years, not between seasons.')
rows=[['Degree / season','Significant difference?','Years with differences']]
for d in DEGREES:
    for s in SEASONS:
        r=omnibus.loc[(omnibus.Degree==d)&(omnibus.Season==s)].iloc[0]; a=sig_pairs(d,s)
        rows.append([f'{label(d)} / {s}', 'Yes' if r.p_value<ALPHA else ('Not established' if pd.notna(r.p_value) else 'Not testable'), ', '.join(f'{int(t.Year_1)}-{int(t.Year_2)}' for t in a.itertuples()) or ('None identified' if r.p_value<ALPHA else '-')])
table(rows,[155,150,199])
p('How to read the findings','Section')
p('Yes means the overall comparison found a statistically significant difference across years. Not established means there was insufficient evidence of a difference, not proof that completion times were unchanged. Listed year pairs met the significance threshold after accounting for multiple comparisons.')
p('All observations and results are fictional. This report makes no claims about an actual institution or the effects of COVID-19. The six overall comparisons are exploratory; the significance threshold was not adjusted across degree and season groups. See the technical appendix for details.','SmallReport')
for d in DEGREES:
    for s in SEASONS:
        page(f'{label(d)} | {s}','STAKEHOLDER FINDINGS')
        z=summary.loc[(summary['Degree.Descr']==d)&(summary.Season==s)].sort_values('Year')
        r=omnibus.loc[(omnibus.Degree==d)&(omnibus.Season==s)].iloc[0]
        slug=f'{d.lower().replace(" ","_")}_{s.lower()}'
        picture(chart_path(f'{slug}_trends.png', 'trends'), FRAME_WIDTH)
        story.append(Spacer(1,14))
        p('What the data show','Section')
        p(f'Median completion time was {z.Median.iloc[0]:.2f} years in 2020 and {z.Median.iloc[-1]:.2f} years in 2024. Annual completion counts ranged from {z.N.min()} to {z.N.max()}.')
        p('The analysis identified a statistically significant difference in median completion times across the five years examined. Follow-up comparisons were conducted to identify which years differed.' if r.p_value<ALPHA else 'The analysis did not find sufficient statistical evidence to conclude that median completion times differed across years.' if pd.notna(r.p_value) else 'The overall comparison across years could not be performed.')
        a=sig_pairs(d,s)
        if not a.empty:
            table([['Years compared','Change in median (years)']] + [[f'{int(t.Year_1)} - {int(t.Year_2)}',f'{t.Median_difference_Year2_minus_Year1:+.2f}'] for t in a.itertuples()],[250,254])
            p('Changes are calculated as the later year minus the earlier year. All listed differences remain significant after accounting for multiple comparisons.','SmallReport')
        elif r.p_value<ALPHA: p('No specific pair of years showed a statistically significant difference after accounting for multiple comparisons.')
        if r.Min_expected<5 or (not a.empty and a.Approximation_warning.any()): p('Caution: small counts in the statistical comparison may make this finding less reliable. See the technical appendix.')
        p('Counts and connected lines are descriptive, not formal trend tests. See the appendix for sample sizes and variability.','SmallReport')
page('Definitions and statistical methods','TECHNICAL APPENDIX A')
p('<b>Completed time:</b> fictional positive duration in years. <b>Completion count:</b> number of synthetic observations in a degree-term group. <b>Median:</b> middle observed duration. <b>IQR:</b> third quartile minus first quartile. Completion year is not entry cohort.')
p('<b>Data preparation:</b> completion times are converted to numeric; missing required values, nonpositive durations, years outside 2020-2024 and unrecognized degree categories are excluded. Term labels must match the specified season and year pattern.')
p('<b>Primary test:</b> Mood\'s median test compares five independent annual groups within each degree-season. The null is equal population medians; the alternative is that at least one differs. Observations equal to the pooled median are assigned below. The chi-square reference distribution has four degrees of freedom. Normality is not required.')
p('<b>Follow-up:</b> all ten two-year Mood comparisons are run only after a significant omnibus result. Each uses its own pooled median, no continuity correction, and Holm adjustment within that family. Alpha is 0.05. The six omnibus p-values are not adjusted across families.')
p('<b>Assumptions and limitations:</b> independent observations are assumed. Expected counts below five are flagged; asymptotic results may be unreliable. IQR describes variability, not precision; confidence intervals are not calculated in this notebook. Counts are descriptive, not graduation rates. No causal COVID or policy inference is supported.')
page('Omnibus test results','TECHNICAL APPENDIX B')
table([['Degree / season','Chi-square','p','Min. expected','Pooled median']]+[[f'{label(r.Degree)} / {r.Season}',fmt(r.Statistic),fmt(r.p_value),f'{r.Min_expected:.2f}',f'{r.Grand_median:.2f}'] for r in omnibus.itertuples()],[190,75,65,85,89],8.5)
p('Each test compares five years (df = 4 when testable). A minimum expected count below five flags a potentially unreliable approximation.')
if not pairwise.empty:
    for (d,s),a in pairwise.groupby(['Degree','Season'],sort=False):
        page(f'{label(d)} | {s}: pairwise tests','TECHNICAL APPENDIX B / CONTINUED')
        table([['Years','Median change','Chi-square','Raw p','Holm p','Min. exp.']]+[[f'{r.Year_1}-{r.Year_2}',f'{r.Median_difference_Year2_minus_Year1:+.2f}',fmt(r.Statistic),fmt(r.p_value),fmt(r.p_Holm),f'{r.Min_expected:.2f}'] for r in a.itertuples()],[86,92,82,80,80,84],8.5)
        p('Median change = later year minus earlier year, in years. Holm p below 0.05 indicates significance within this family. Expected counts below five warrant caution.')
for d in DEGREES:
    page(f'{label(d)}: descriptive statistics','TECHNICAL APPENDIX C')
    z=summary.loc[summary['Degree.Descr']==d]
    table([['Season','Year','N','Median','Q1','Q3','IQR']]+[[r.Season,str(r.Year),str(r.N),f'{r.Median:.2f}',f'{r.Q1:.2f}',f'{r.Q3:.2f}',f'{r.IQR:.2f}'] for s in SEASONS for r in z.loc[z.Season==s].sort_values('Year').itertuples()],[100,64,60,70,70,70,70],9)
    p('Durations are in years. Quartiles and IQR describe observed variation.')
# One term per page: no image tables or side-by-side layout.
for d in DEGREES:
    for s in SEASONS:
        for y in YEARS:
            page(f'{label(d)} | {s} {y}', 'TECHNICAL APPENDIX D')
            slug = f'{d.lower().replace(" ", "_")}_{s.lower()}_{y}'
            p('Completion-time distribution', 'Kicker')
            story.append(scaled_image(chart_path(f'hist_{slug}.png', 'histograms'), FRAME_WIDTH - 24, 245))
            story.append(Spacer(1, 14))
            p('Completion-time boxplot', 'Kicker')
            story.append(scaled_image(chart_path(f'box_{slug}.png', 'boxplots'), FRAME_WIDTH - 24, 190))
            story.append(Spacer(1, 12))
            p('Histograms use five bins per group; bin boundaries can differ. Boxplots show quartiles, median, 1.5-IQR whiskers and potential outliers.', 'SmallReport')
def footer(canvas, doc):
    canvas.setStrokeColor(teal); canvas.line(54,43,558,43); canvas.setFont('Helvetica',8); canvas.setFillColor(navy); canvas.drawString(54,30,'Synthetic degree completion analysis | 2020-2024'); canvas.drawRightString(558,30,str(doc.page))
SimpleDocTemplate(str(REPORT_PATH),pagesize=letter,rightMargin=54,leftMargin=54,topMargin=48,bottomMargin=58,title='Synthetic degree completion patterns 2020-2024',author='Public portfolio demonstration').build(story,onFirstPage=footer,onLaterPages=footer)
print(f'Report saved to {REPORT_PATH.resolve()}')
