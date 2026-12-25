from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, KeepTogether
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.units import mm
from pathlib import Path

font='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
bold='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
pdfmetrics.registerFont(TTFont('DV',font)); pdfmetrics.registerFont(TTFont('DV-Bold',bold))
out='report/zippto_cfo_memo_v1.1.pdf'
doc=SimpleDocTemplate(out,pagesize=A4,rightMargin=17*mm,leftMargin=17*mm,topMargin=16*mm,bottomMargin=16*mm)
styles=getSampleStyleSheet()
styles.add(ParagraphStyle(name='TitleDV',parent=styles['Title'],fontName='DV-Bold',fontSize=20,leading=24,textColor=colors.HexColor('#152238'),alignment=TA_CENTER,spaceAfter=4))
styles.add(ParagraphStyle(name='Sub',parent=styles['Normal'],fontName='DV',fontSize=9,leading=13,textColor=colors.HexColor('#526174'),alignment=TA_CENTER,spaceAfter=14))
styles.add(ParagraphStyle(name='H',parent=styles['Heading2'],fontName='DV-Bold',fontSize=12,leading=15,textColor=colors.HexColor('#152238'),spaceBefore=10,spaceAfter=5))
styles.add(ParagraphStyle(name='BodyDV',parent=styles['BodyText'],fontName='DV',fontSize=8.6,leading=12,spaceAfter=5))
styles.add(ParagraphStyle(name='SmallDV',parent=styles['BodyText'],fontName='DV',fontSize=7.4,leading=10,spaceAfter=3))
styles.add(ParagraphStyle(name='Callout',parent=styles['BodyText'],fontName='DV-Bold',fontSize=9.2,leading=13,textColor=colors.HexColor('#152238'),backColor=colors.HexColor('#EEF3F8'),borderPadding=8,spaceBefore=4,spaceAfter=8))
P=lambda x,st='BodyDV': Paragraph(x,styles[st])
story=[]
story += [P('ZIPPTO | NIGHT OWL','TitleDV'),P('CFO decision memo · Dataset v1.1 · 16-week order dataset · Night programme launched 28 September 2026','Sub')]
story += [P('Decision','H')]
story += [P('Do not continue a blanket free-delivery subsidy from midnight to 4 AM. Night orders have negative contribution margin after allocating the full fixed night-store cost, while day orders are strongly positive. Keep any night service tightly targeted and require city-level contribution improvement before scaling.','Callout')]
story += [P('What the data says','H')]
metrics=[['Metric','Result'],['Clean delivered orders (all 16 weeks)','316,981'],['Delivered orders since launch','173,726'],['Night orders since launch','29,343 (16.89%)'],['Night AOV / Day AOV','₹475.08 / ₹575.30'],['Night on-time / Day on-time','80.31% / 66.58%'],['Night CM / Day CM','-₹24.36 / +₹94.88 per order'],['Night repeat rate','85.72% (7,687 / 8,968)'],['Refund rate, night / day','2.72% / 1.81%']]
t=Table([[P(str(c),'SmallDV') for c in r] for r in metrics],colWidths=[83*mm,83*mm],repeatRows=1)
t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#E7EDF4')),('TEXTCOLOR',(0,0),(-1,0),colors.HexColor('#152238')),('FONTNAME',(0,0),(-1,-1),'DV'),('GRID',(0,0),(-1,-1),0.35,colors.HexColor('#D6DEE8')),('VALIGN',(0,0),(-1,-1),'TOP'),('LEFTPADDING',(0,0),(-1,-1),6),('RIGHTPADDING',(0,0),(-1,-1),6),('TOPPADDING',(0,0),(-1,-1),5),('BOTTOMPADDING',(0,0),(-1,-1),5)]))
story.append(t)
story += [P('City economics','H')]
city=[['City','Net GMV since launch','Night CM / order'],['Bengaluru','₹32.12M','-₹4.69'],['Mumbai','₹29.16M','-₹12.34'],['Gurugram','₹17.02M','-₹53.49'],['Hyderabad','₹16.82M','-₹54.67']]
t=Table([[P(str(c),'SmallDV') for c in r] for r in city],colWidths=[50*mm,60*mm,56*mm])
t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#E7EDF4')),('GRID',(0,0),(-1,-1),0.35,colors.HexColor('#D6DEE8')),('VALIGN',(0,0),(-1,-1),'TOP'),('LEFTPADDING',(0,0),(-1,-1),6),('TOPPADDING',(0,0),(-1,-1),5),('BOTTOMPADDING',(0,0),(-1,-1),5)]))
story.append(t)
story += [P('Customer experiment','H'),P('Night orders per assigned user were 0.7467 in the free-delivery group and 0.6501 in control, a +14.85% relative lift. The denominator includes all assigned users, including those with zero night orders (21,098 free-delivery; 20,902 control). This is evidence of higher order frequency, not proof that the subsidy generated incremental contribution profit. Evaluate future incentives on contribution profit per assigned customer, not order count alone.')]
story += [P('Recommended actions','H'),P('1. Stop blanket free night delivery. 2. Retain a paid night service only where city-level economics improve; Bengaluru is closest to break-even. 3. Redesign Hyderabad and Gurugram night operations (store footprint, rider sourcing, minimum basket and service window). 4. Require positive city-level contribution for four consecutive weeks before scaling. 5. Run any future incentive as a randomized test with contribution profit per assigned customer as the primary outcome.')]
story += [P('Methodology and data quality','H'),P('The v1.1 package README states that its data files are unchanged from v1; v1.1 adds the README and questions.md. This run was performed directly from the uploaded v1.1 ZIP. The raw file contains 340,249 rows. Deduplication by order_id removed 3,702 extra rows, including 1,133 exact duplicate rows; app records were preferred over legacy POS copies. 900 unique test orders were excluded. UTC timestamps ending in Z (102,224 rows) were converted to IST; naive timestamps were interpreted as IST. City aliases were normalized. Refund adjustment rows (10,005 rows) were linked to base order IDs and retained as negative refund_gmv adjustments, not counted as delivered orders.')]
story += [P('Contribution margin = 22% × (GMV − discount − refunded GMV) + delivery fee − hour-specific rider cost − ₹7 packaging. Fixed night-store cost is ₹2,300 per night-enabled store-night for every calendar night from launch through the last data date. This includes 16 stores × 56 nights = 896 store-nights and ₹20,60,800 total fixed cost, including zero-order store-nights. The fixed cost is allocated across each city’s night orders for city-level unit economics. Day orders have no night-store charge. On-time means delivered_minutes ≤ promised_minutes. Night means 00:00–03:59 IST; since launch means on/after 28 September 2026 00:00 IST.')]
story += [P('All 12 answers and the corresponding SQL are included in outputs/12_business_answers.csv and sql/12_questions.sql. The cleaned order-level data is in outputs/clean_orders.csv.','SmallDV')]
def footer(canvas,doc):
    canvas.saveState(); canvas.setFont('DV',7); canvas.setFillColor(colors.HexColor('#68778A'))
    canvas.drawString(17*mm,9*mm,'Zippto Night Owl · v1.1')
    canvas.drawRightString(A4[0]-17*mm,9*mm,f'Page {doc.page}')
    canvas.restoreState()
doc.build(story,onFirstPage=footer,onLaterPages=footer)
print(out)
