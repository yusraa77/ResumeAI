
import streamlit as st
import pdfplumber
import json
import re
import io
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.units import cm
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer,
    Table, TableStyle, Image, HRFlowable,
    PageBreak, KeepTogether
)
from pathlib import Path
# =====================================
# PAGE CONFIGURATION
# =====================================

st.set_page_config(
    page_title="ResumeAI",
    page_icon="📄",
    layout="wide"
)

NAVY = "#142B49"
TURQUOISE = "#16A89A"
LIGHT_BLUE = "#DCE6EF"

# =====================================
# CUSTOM DESIGN
# =====================================

st.markdown("""
<style>

.stApp {
    background-color: #F4F7FB;
}

.block-container {
    max-width: 1200px;
    padding-top: 2rem;
    padding-bottom: 3rem;
}

h1, h2, h3 {
    color: #142B49 !important;
}

p, label {
    color: #34465E;
}

.stButton > button,
.stDownloadButton > button {
    background-color: #16A89A;
    color: white;
    border: none;
    border-radius: 10px;
    padding: 12px;
    font-weight: bold;
}

.stButton > button:hover,
.stDownloadButton > button:hover {
    background-color: #11877D;
    color: white;
}

[data-testid="stMetric"] {
    background-color: white;
    padding: 20px;
    border-radius: 12px;
    border: 1px solid #DCE6EF;
}

[data-testid="stMetricValue"] {
    color: #16A89A;
}

</style>
""", unsafe_allow_html=True)

# =====================================
# LOAD SKILLS DATABASE
# =====================================

config_path = Path(__file__).resolve().parent / "skills_config.json"

with open(config_path, "r", encoding="utf-8") as file:
    config = json.load(file)

skills_database = config["skills_database"]
skill_aliases = config["skill_aliases"]
recommendations = config["recommendations"]

# =====================================
# SKILL EXTRACTION
# =====================================

def extract_skills_with_aliases(text):

    extracted = []

    for skill in skills_database:

        terms = [skill] + skill_aliases.get(skill, [])

        for term in terms:

            pattern = (
                r'(?<!\w)' +
                re.escape(term) +
                r'(?!\w)'
            )

            if re.search(pattern, text, re.IGNORECASE):
                extracted.append(skill)
                break

    return extracted


# =====================================
# DONUT CHART FOR PDF
# =====================================

def create_donut_chart(matched, missing):

    buffer = io.BytesIO()

    values = [len(matched), len(missing)]

    if sum(values) == 0:
        values = [1, 0]

    fig, ax = plt.subplots(figsize=(5, 4))

    ax.pie(
        values,
        labels=["Matched", "Missing"],
        colors=[TURQUOISE, LIGHT_BLUE],
        autopct="%1.1f%%" if sum(values) > 0 else None,
        startangle=90,
        pctdistance=0.78,
        wedgeprops={
            "width": 0.38,
            "edgecolor": "white"
        }
    )

    ax.set_title(
        "Job Skill Match",
        color=NAVY,
        fontsize=14
    )

    fig.tight_layout()

    fig.savefig(
        buffer,
        format="png",
        dpi=150,
        bbox_inches="tight"
    )

    plt.close(fig)
    buffer.seek(0)

    return buffer


# =====================================
# BAR CHART FOR PDF
# =====================================

def create_bar_chart(matched, missing):

    buffer = io.BytesIO()

    labels = ["Matched Skills", "Missing Skills"]

    values = [len(matched), len(missing)]

    fig, ax = plt.subplots(figsize=(6, 4))

    bars = ax.bar(
        labels,
        values,
        color=[TURQUOISE, "#D69B36"],
        width=0.55
    )

    ax.bar_label(bars, padding=4)

    ax.set_title(
        "Skills Comparison",
        color=NAVY,
        fontsize=14
    )

    ax.set_ylabel("Number of Skills")

    ax.set_ylim(
        0,
        max(values + [1]) * 1.25
    )

    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    fig.tight_layout()

    fig.savefig(
        buffer,
        format="png",
        dpi=150,
        bbox_inches="tight"
    )

    plt.close(fig)
    buffer.seek(0)

    return buffer


# =====================================
# PDF REPORT GENERATOR
# =====================================

def generate_pdf_report(
    cv_skills,
    required_skills,
    matched,
    missing,
    percentage
):

    pdf_buffer = io.BytesIO()

    doc = SimpleDocTemplate(
        pdf_buffer,
        pagesize=A4,
        rightMargin=1.5 * cm,
        leftMargin=1.5 * cm,
        topMargin=1.2 * cm,
        bottomMargin=1.2 * cm
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "ReportTitle",
        parent=styles["Title"],
        fontSize=25,
        textColor=colors.HexColor(NAVY),
        alignment=TA_CENTER,
        spaceAfter=4
    )

    subtitle_style = ParagraphStyle(
        "Subtitle",
        parent=styles["Normal"],
        fontSize=10,
        textColor=colors.HexColor(TURQUOISE),
        alignment=TA_CENTER,
        spaceAfter=10
    )

    heading_style = ParagraphStyle(
        "SectionHeading",
        parent=styles["Heading2"],
        fontSize=13,
        textColor=colors.HexColor(NAVY),
        spaceBefore=7,
        spaceAfter=6,
        keepWithNext=True
    )

    normal_style = ParagraphStyle(
        "ReportText",
        parent=styles["Normal"],
        fontSize=9,
        leading=12,
        textColor=colors.HexColor("#34465E")
    )

    small_style = ParagraphStyle(
        "SmallText",
        parent=styles["Normal"],
        fontSize=8.5,
        leading=11,
        textColor=colors.HexColor("#34465E")
    )

    story = []

    # =================================
    # PAGE 1: SUMMARY AND ANALYTICS
    # =================================

    story.append(
        Paragraph("ResumeAI", title_style)
    )

    story.append(
        Paragraph(
            "Your Career, Smarter.",
            subtitle_style
        )
    )

    story.append(
        HRFlowable(
            width="100%",
            thickness=2,
            color=colors.HexColor(TURQUOISE)
        )
    )

    story.append(Spacer(1, 10))

    story.append(
        Paragraph(
            "Resume Analysis Report",
            heading_style
        )
    )

    # Summary Table

    summary_data = [
        ["Analysis Metric", "Result"],
        ["Job Match", f"{percentage:.2f}%"],
        ["CV Skills", str(len(cv_skills))],
        ["Required Skills", str(len(required_skills))],
        ["Matched Skills", str(len(matched))],
        ["Missing Skills", str(len(missing))]
    ]

    summary_table = Table(
        summary_data,
        colWidths=[8.5 * cm, 8.5 * cm]
    )

    summary_table.setStyle(
        TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0),
             colors.HexColor(NAVY)),
            ("TEXTCOLOR", (0, 0), (-1, 0),
             colors.white),
            ("BACKGROUND", (0, 1), (-1, -1),
             colors.HexColor("#F1F6FA")),
            ("TEXTCOLOR", (0, 1), (-1, -1),
             colors.HexColor(NAVY)),
            ("GRID", (0, 0), (-1, -1), 0.5,
             colors.HexColor(LIGHT_BLUE)),
            ("PADDING", (0, 0), (-1, -1), 6)
        ])
    )

    story.append(summary_table)

    # Analytics Charts

    story.append(
        Paragraph(
            "Skills Analytics",
            heading_style
        )
    )

    donut_buffer = create_donut_chart(
        matched,
        missing
    )

    bar_buffer = create_bar_chart(
        matched,
        missing
    )

    chart_table = Table(
        [[
            Image(
                donut_buffer,
                width=7.8 * cm,
                height=5.5 * cm
            ),
            Image(
                bar_buffer,
                width=7.8 * cm,
                height=5.5 * cm
            )
        ]],
        colWidths=[8.5 * cm, 8.5 * cm]
    )

    chart_table.setStyle(
        TableStyle([
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("ALIGN", (0, 0), (-1, -1), "CENTER"),
            ("LEFTPADDING", (0, 0), (-1, -1), 0),
            ("RIGHTPADDING", (0, 0), (-1, -1), 0)
        ])
    )

    story.append(chart_table)

    # =================================
    # PAGE 2: SKILLS AND RECOMMENDATIONS
    # =================================

    story.append(PageBreak())

    story.append(
        Paragraph(
            "Resume Skills Analysis",
            title_style
        )
    )

    story.append(
        Paragraph(
            "Skills Overview and Improvement Plan",
            subtitle_style
        )
    )

    story.append(
        HRFlowable(
            width="100%",
            thickness=2,
            color=colors.HexColor(TURQUOISE)
        )
    )

    # Extracted CV Skills in Two Columns

    story.append(
        Paragraph(
            "Extracted CV Skills",
            heading_style
        )
    )

    skill_rows = []

    for i in range(0, len(cv_skills), 2):

        left_skill = cv_skills[i]

        right_skill = (
            cv_skills[i + 1]
            if i + 1 < len(cv_skills)
            else ""
        )

        skill_rows.append([
            Paragraph(f"• {left_skill}", small_style),
            Paragraph(
                f"• {right_skill}" if right_skill else "",
                small_style
            )
        ])

    if skill_rows:

        skills_table = Table(
            skill_rows,
            colWidths=[8.5 * cm, 8.5 * cm]
        )

        skills_table.setStyle(
            TableStyle([
                ("BACKGROUND", (0, 0), (-1, -1),
                 colors.HexColor("#F1F6FA")),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("LEFTPADDING", (0, 0), (-1, -1), 8),
                ("RIGHTPADDING", (0, 0), (-1, -1), 8),
                ("TOPPADDING", (0, 0), (-1, -1), 4),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
                ("LINEBELOW", (0, 0), (-1, -1), 0.3,
                 colors.HexColor(LIGHT_BLUE))
            ])
        )

        story.append(skills_table)

    # Matched and Missing Skills Side by Side

    story.append(
        Paragraph(
            "Skills Comparison",
            heading_style
        )
    )

    matched_content = [
        Paragraph(
            "<b>Matched Skills</b>",
            normal_style
        )
    ]

    for skill in matched:
        matched_content.append(
            Paragraph(f"✓ {skill}", small_style)
        )

    if not matched:
        matched_content.append(
            Paragraph("No matched skills.", small_style)
        )

    missing_content = [
        Paragraph(
            "<b>Missing Skills</b>",
            normal_style
        )
    ]

    for skill in missing:
        missing_content.append(
            Paragraph(f"• {skill}", small_style)
        )

    if not missing:
        missing_content.append(
            Paragraph("No missing skills.", small_style)
        )

    comparison_table = Table(
        [[matched_content, missing_content]],
        colWidths=[8.5 * cm, 8.5 * cm]
    )

    comparison_table.setStyle(
        TableStyle([
            ("BACKGROUND", (0, 0), (0, 0),
             colors.HexColor("#E4F5F1")),
            ("BACKGROUND", (1, 0), (1, 0),
             colors.HexColor("#F1F6FA")),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("BOX", (0, 0), (-1, -1), 0.5,
             colors.HexColor(LIGHT_BLUE)),
            ("INNERGRID", (0, 0), (-1, -1), 0.5,
             colors.HexColor(LIGHT_BLUE)),
            ("LEFTPADDING", (0, 0), (-1, -1), 9),
            ("RIGHTPADDING", (0, 0), (-1, -1), 9),
            ("TOPPADDING", (0, 0), (-1, -1), 8),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 8)
        ])
    )

    story.append(comparison_table)

    # Skill Improvement Recommendations

    story.append(
        Paragraph(
            "Skill Improvement Recommendations",
            heading_style
        )
    )

    if missing:

        for skill in missing:

            suggestion = recommendations.get(
                skill,
                "Consider learning and practicing this skill."
            )

            recommendation_text = (
                f"<b>{skill}:</b> {suggestion}"
            )

            story.append(
                Paragraph(
                    recommendation_text,
                    small_style
                )
            )

            story.append(Spacer(1, 5))

    else:

        story.append(
            Paragraph(
                "No additional recommendations needed.",
                normal_style
            )
        )

    # Footer

    story.append(Spacer(1, 10))

    story.append(
        HRFlowable(
            width="100%",
            thickness=1,
            color=colors.HexColor(LIGHT_BLUE)
        )
    )

    story.append(
        Paragraph(
            "Generated by ResumeAI | Your Career, Smarter.",
            subtitle_style
        )
    )

    # Generate PDF

    doc.build(story)

    pdf_buffer.seek(0)

    return pdf_buffer.getvalue()



# =====================================
# MAIN INTERFACE
# =====================================

st.markdown("""
<style>

.hero-box {
    background: linear-gradient(135deg, #101D35, #1D3B5C);
    padding: 40px;
    border-radius: 18px;
    margin-bottom: 30px;
}

.hero-box h1 {
    color: white !important;
    font-size: 42px !important;
}

.hero-box .tagline {
    color: #55D6C2 !important;
    font-size: 21px;
    font-weight: 600;
}

.hero-box .description {
    color: #D4DFEC !important;
}

</style>

<div class="hero-box">
<h1>📄 ResumeAI</h1>
<p class="tagline">Your Career, Smarter.</p>
<p class="description">
Analyze your resume, discover skill gaps,
and improve your career opportunities.
</p>
</div>

""", unsafe_allow_html=True)

# =====================================
# RESUME UPLOAD
# =====================================

st.markdown("## 📄 Upload Your Resume")

uploaded_file = st.file_uploader(
    "Upload your CV (PDF)",
    type=["pdf"]
)

# =====================================
# JOB DESCRIPTION
# =====================================

st.markdown("## 💼 Job Description")

job_description = st.text_area(
    "Paste the job description here:",
    height=200,
    placeholder="Enter job requirements..."
)

# =====================================
# ANALYZE RESUME
# =====================================

st.divider()

if st.button(
    "🔍 Analyze Resume",
    type="primary",
    use_container_width=True
):

    if uploaded_file is None:

        st.warning("Please upload your resume first.")

    elif not job_description.strip():

        st.warning("Please enter a job description.")

    else:

        try:

            # Extract PDF text

            with pdfplumber.open(
                io.BytesIO(uploaded_file.getvalue())
            ) as pdf:

                resume_text = "\n".join(
                    page.extract_text() or ""
                    for page in pdf.pages
                )

            if not resume_text.strip():

                st.error(
                    "No readable text found in the PDF."
                )

            else:

                # Extract skills

                cv_skills = extract_skills_with_aliases(
                    resume_text
                )

                required_skills = extract_skills_with_aliases(
                    job_description
                )

                cv_set = set(cv_skills)
                job_set = set(required_skills)

                matched = sorted(cv_set & job_set)
                missing = sorted(job_set - cv_set)

                percentage = (
                    len(matched) / len(job_set) * 100
                    if job_set else 0
                )

                if not job_set:

                    st.warning(
                        "No recognized skills found in the job description."
                    )

                else:

                    # =====================================
                    # RESULTS
                    # =====================================

                    st.divider()

                    st.markdown(
                        "## 📊 Resume Analysis Results"
                    )

                    col1, col2, col3 = st.columns(3)

                    col1.metric(
                        "Job Match",
                        f"{percentage:.2f}%"
                    )

                    col2.metric(
                        "Matched Skills",
                        len(matched)
                    )

                    col3.metric(
                        "Missing Skills",
                        len(missing)
                    )

                    st.progress(percentage / 100)

                    # =====================================
                    # ANALYTICS DASHBOARD
                    # =====================================

                    st.divider()

                    st.markdown(
                        "## 📈 Skills Analytics Dashboard"
                    )

                    chart_col1, chart_col2 = st.columns(2)

                    with chart_col1:

                        st.markdown("### Skills Distribution")

                        fig1, ax1 = plt.subplots(
                            figsize=(5, 4)
                        )

                        ax1.pie(
                            [len(matched), len(missing)],
                            labels=["Matched", "Missing"],
                            colors=[TURQUOISE, LIGHT_BLUE],
                            autopct="%1.1f%%",
                            startangle=90,
                            pctdistance=0.78,
                            wedgeprops={
                                "width": 0.38,
                                "edgecolor": "white"
                            }
                        )

                        ax1.set_title(
                            "Job Skill Match",
                            color=NAVY
                        )

                        fig1.tight_layout()

                        st.pyplot(fig1)

                        plt.close(fig1)

                    with chart_col2:

                        st.markdown("### Skills Comparison")

                        fig2, ax2 = plt.subplots(
                            figsize=(5, 4)
                        )

                        labels = [
                            "Matched Skills",
                            "Missing Skills"
                        ]

                        counts = [
                            len(matched),
                            len(missing)
                        ]

                        bars = ax2.bar(
                            labels,
                            counts,
                            color=[TURQUOISE, "#D69B36"]
                        )

                        ax2.bar_label(bars, padding=4)

                        ax2.set_title(
                            "Skills Overview",
                            color=NAVY
                        )

                        ax2.set_ylabel("Number of Skills")

                        ax2.set_ylim(
                            0,
                            max(counts + [1]) * 1.25
                        )

                        ax2.spines["top"].set_visible(False)
                        ax2.spines["right"].set_visible(False)

                        fig2.tight_layout()

                        st.pyplot(fig2)

                        plt.close(fig2)

                    # =====================================
                    # EXTRACTED CV SKILLS
                    # =====================================

                    st.divider()

                    st.markdown("## 🔎 Extracted CV Skills")

                    if cv_skills:

                        st.write(", ".join(cv_skills))

                    else:

                        st.info("No recognized skills found.")

                    # =====================================
                    # MATCHED SKILLS
                    # =====================================

                    st.markdown("## ✅ Matched Skills")

                    if matched:

                        for skill in matched:
                            st.success(f"✓ {skill}")

                    else:

                        st.info("No matched skills found.")

                    # =====================================
                    # MISSING SKILLS
                    # =====================================

                    st.markdown("## ❌ Missing Skills")

                    if missing:

                        for skill in missing:
                            st.write(f"• {skill}")

                    else:

                        st.success(
                            "All recognized job skills are matched!"
                        )

                    # =====================================
                    # SKILL IMPROVEMENT RECOMMENDATIONS
                    # =====================================

                    st.markdown(
                        "## 💡 Skill Improvement Recommendations"
                    )

                    if missing:

                        for skill in missing:

                            suggestion = recommendations.get(
                                skill,
                                "Consider learning and practicing this skill."
                            )

                            st.info(
                                f"**{skill}:** {suggestion}"
                            )

                    else:

                        st.success(
                            "No additional recommendations needed."
                        )

                    # =====================================
                    # ANALYSIS SUMMARY
                    # =====================================

                    st.divider()

                    st.markdown("## 📋 Analysis Summary")

                    st.write(
                        f"Total CV Skills: {len(cv_skills)}"
                    )

                    st.write(
                        f"Required Skills: {len(job_set)}"
                    )

                    st.write(
                        f"Matched Skills: {len(matched)}"
                    )

                    st.write(
                        f"Missing Skills: {len(missing)}"
                    )

                    # =====================================
                    # DOWNLOAD PDF REPORT
                    # =====================================

                    st.divider()

                    st.markdown(
                        "## 📥 Download Your Analysis Report"
                    )

                    st.write(
                        "Download your professional PDF report "
                        "with analysis results, charts, "
                        "and skill improvement recommendations."
                    )

                    pdf_report = generate_pdf_report(
                        cv_skills,
                        required_skills,
                        matched,
                        missing,
                        percentage
                    )

                    st.download_button(
                        label="📄 Download PDF Report",
                        data=pdf_report,
                        file_name="ResumeAI_Analysis_Report.pdf",
                        mime="application/pdf",
                        use_container_width=True
                    )

                    st.success(
                        "Resume analysis completed successfully!"
                    )

        except Exception as e:

            st.error(f"Analysis Error: {e}")

