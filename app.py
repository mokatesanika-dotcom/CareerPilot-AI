import streamlit as st
import pdfplumber
import re
from urllib.parse import quote_plus

# ---------------- PAGE SETTINGS ----------------
st.set_page_config(page_title="CareerPilot AI", page_icon="🚀", layout="wide")
# ---------------- PURPLE THEME CSS ----------------
st.markdown("""
<style>

/* Sidebar background */
section[data-testid="stSidebar"] {
    background-color: #E8E3FF;
}

/* All buttons */
div.stButton > button {
    background-color: #6C63FF;
    color: white;
    border: none;
    border-radius: 8px;
    font-weight: 600;
}
div.stButton > button p {
    color: white;
}

/* Button hover */
div.stButton > button:hover {
    background-color: #5548D9;
    color: white;
    border: none;
}

/* File uploader button (fixed: div, not section) */
div[data-testid="stFileUploader"] button {
    background-color: #6C63FF;
    color: white;
    border: none;
    border-radius: 8px;
}
div[data-testid="stFileUploader"] button:hover {
    background-color: #5548D9;
    color: white;
}

/* Headings */
h1, h2, h3 {
    color: #4C1D95;
}

/* Info box only (success/warning rahtil tase) */
div[data-testid="stAlert"]:has([data-testid="stAlertContentInfo"]) {
    background-color: #F3EEFF;
    border-radius: 10px;
}
div[data-testid="stAlert"]:has([data-testid="stAlertContentInfo"]) * {
    color: #4C1D95;
}

</style>
""", unsafe_allow_html=True)
# ---------------- SKILLS ----------------
ALL_SKILLS = [
    "Python", "SQL", "Excel", "Power BI", "Tableau",
    "Machine Learning", "Statistics", "Data Analysis",
    "Data Cleaning", "Data Visualization", "Pandas",
    "NumPy", "Scikit-learn", "MySQL", "ETL",
    "Communication", "R", "Dashboard"
]

CAREER_SKILLS = {
    "Data Analyst": [
        "Python", "SQL", "Excel", "Power BI", "Tableau",
        "Statistics", "Data Analysis", "Data Cleaning",
        "Data Visualization", "Dashboard"
    ],
    "Data Scientist": [
        "Python", "SQL", "Machine Learning", "Statistics",
        "Pandas", "NumPy", "Scikit-learn", "Data Analysis"
    ],
    "Python Developer": [
        "Python", "SQL", "MySQL", "Pandas", "NumPy", "Communication"
    ],
    "Business Analyst": [
        "Excel", "SQL", "Power BI", "Communication",
        "Data Analysis", "Data Visualization", "Dashboard"
    ]
}

# ---------------- INTERVIEW QUESTIONS ----------------
INTERVIEW_QUESTIONS = {
    "Data Analyst": [
        {
            "question": "Tell me about yourself.",
            "answer": "My name is Sanika. I have completed my B.Sc. in Data Science. I have knowledge of Python, SQL, Excel and Power BI. I have worked on data analysis and machine learning projects. I am looking for an opportunity to start my career as a Data Analyst.",
            "keywords": ["b.sc", "data science", "python", "sql", "excel", "power bi", "data analyst"]
        },
        {
            "question": "What is Data Analysis?",
            "answer": "Data Analysis is the process of collecting, cleaning and examining data to find useful information and make better decisions.",
            "keywords": ["data", "cleaning", "examining", "information", "decisions"]
        },
        {
            "question": "What is SQL?",
            "answer": "SQL stands for Structured Query Language. It is used to store, manage and retrieve data from databases.",
            "keywords": ["structured query language", "database", "retrieve", "data"]
        },
        {
            "question": "What is the difference between WHERE and HAVING?",
            "answer": "WHERE filters individual rows before grouping. HAVING filters groups after using GROUP BY.",
            "keywords": ["filters", "rows", "groups", "group by"]
        },
        {
            "question": "What is a Dashboard?",
            "answer": "A dashboard is a visual display of important information using charts, graphs and key performance indicators.",
            "keywords": ["visual", "charts", "graphs", "information", "indicators"]
        },
        {
            "question": "What is Data Cleaning?",
            "answer": "Data Cleaning is the process of finding and correcting missing, duplicate or incorrect values in a dataset.",
            "keywords": ["missing", "duplicate", "incorrect", "dataset", "values"]
        },
        {
            "question": "What is the use of Excel?",
            "answer": "Excel is used for data entry, calculations, data cleaning, analysis, charts and reports.",
            "keywords": ["data", "calculations", "analysis", "charts", "reports"]
        },
        {
            "question": "What is Power BI?",
            "answer": "Power BI is a business intelligence tool used to connect, analyze and visualize data through interactive reports and dashboards.",
            "keywords": ["business intelligence", "visualize", "data", "reports", "dashboards"]
        },
        {
            "question": "What is Python used for in Data Analysis?",
            "answer": "Python is used for data cleaning, data analysis, automation and visualization. Libraries like Pandas and NumPy help to work with data.",
            "keywords": ["data cleaning", "analysis", "automation", "pandas", "numpy"]
        },
        {
            "question": "Why should we hire you?",
            "answer": "I am a quick learner and hardworking person. I have knowledge of Python, SQL, Excel and Power BI. I am ready to learn new skills and contribute to the company.",
            "keywords": ["quick learner", "hardworking", "python", "sql", "excel", "learn"]
        }
    ],
    "Data Scientist": [
        {
            "question": "What is Machine Learning?",
            "answer": "Machine Learning is a part of Artificial Intelligence that allows computers to learn from data and make predictions.",
            "keywords": ["artificial intelligence", "learn", "data", "predictions"]
        },
        {
            "question": "What is supervised learning?",
            "answer": "Supervised learning is a type of machine learning where a model learns from labelled data.",
            "keywords": ["machine learning", "model", "labelled data"]
        },
        {
            "question": "What is overfitting?",
            "answer": "Overfitting happens when a model learns the training data too closely and performs poorly on new data.",
            "keywords": ["model", "training data", "new data", "poorly"]
        },
        {
            "question": "What is Pandas?",
            "answer": "Pandas is a Python library used for data manipulation and analysis.",
            "keywords": ["python", "library", "data", "analysis"]
        },
        {
            "question": "What is the difference between classification and regression?",
            "answer": "Classification predicts categories, while regression predicts continuous numerical values.",
            "keywords": ["categories", "regression", "numerical", "values"]
        }
    ],
    "Python Developer": [
        {
            "question": "What is Python?",
            "answer": "Python is a high-level programming language known for its simple syntax and readability.",
            "keywords": ["programming language", "syntax", "readability"]
        },
        {
            "question": "What is a list in Python?",
            "answer": "A list is a collection in Python that stores multiple items in a single variable. Lists are changeable.",
            "keywords": ["collection", "multiple", "items", "changeable"]
        },
        {
            "question": "What is a function?",
            "answer": "A function is a reusable block of code that performs a specific task.",
            "keywords": ["reusable", "block of code", "task"]
        },
        {
            "question": "What is a dictionary in Python?",
            "answer": "A dictionary stores data in key-value pairs.",
            "keywords": ["key", "value", "pairs", "data"]
        }
    ],
    "Business Analyst": [
        {
            "question": "What is a Business Analyst?",
            "answer": "A Business Analyst understands business needs, analyzes information and helps improve business processes.",
            "keywords": ["business", "analyzes", "needs", "processes"]
        },
        {
            "question": "What is a requirement?",
            "answer": "A requirement describes what a business or user needs from a product, system or project.",
            "keywords": ["business", "user", "needs", "project"]
        },
        {
            "question": "Why is data important in business?",
            "answer": "Data helps businesses understand performance, identify problems and make better decisions.",
            "keywords": ["performance", "problems", "decisions", "business"]
        }
    ]
}

# ---------------- FUNCTIONS ----------------
def extract_text(uploaded_file):
    extracted = ""
    try:
        with pdfplumber.open(uploaded_file) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    extracted += page_text + "\n"
    except Exception:
        st.error("Unable to read this PDF. Please upload another PDF.")
    return extracted


def detect_name(text):
    for line in text.split("\n"):
        line = line.strip()
        if line and len(line.split()) <= 4:
            if not any(word in line.lower() for word in [
                "resume", "email", "phone", "mobile", "address"
            ]):
                return line
    return "Candidate"


def detect_skills(text):
    text_lower = text.lower()
    return [skill for skill in ALL_SKILLS if skill.lower() in text_lower]


def extract_section(text, heading):
    pattern = rf"{heading}[\s\S]*?(?=\n[A-Z][A-Z\s]{{2,}}\n|$)"
    match = re.search(pattern, text, re.IGNORECASE)
    return match.group(0) if match else ""


def match_skills(user_skills, required_skills):
    user_lower = [skill.lower() for skill in user_skills]
    matched = [skill for skill in required_skills if skill.lower() in user_lower]
    missing = [skill for skill in required_skills if skill.lower() not in user_lower]
    return matched, missing


def score_match(matched, required):
    if not required:
        return 0
    return int((len(matched) / len(required)) * 100)


# ---------------- SESSION STATE ----------------
defaults = {
    "resume_text": "",
    "resume_skills": [],
    "candidate_name": "Candidate",
    "interview_index": 0,
    "interview_career": "Data Analyst",
    "interview_feedback": {}
}
for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value

# ---------------- SIDEBAR ----------------
st.sidebar.title("🚀 CareerPilot AI")
st.sidebar.write("Your Personal AI Career Partner")

page = st.sidebar.radio(
    "Choose Feature",
    [
        "Resume Analyzer",
        "Career Skill Matching",
        "Job Description Matching",
        "Resume Improvement",
        "Professional Summary",
        "ATS Keywords",
        "Learning Roadmap",
        "AI Interview Coach",
        "AI Job Finder"
    ]
)

career_goal = st.sidebar.selectbox(
    "Select Your Career Goal",
    ["Data Analyst", "Data Scientist", "Python Developer", "Business Analyst"]
)

if career_goal != st.session_state.interview_career:
    st.session_state.interview_career = career_goal
    st.session_state.interview_index = 0
    st.session_state.interview_feedback = {}

st.sidebar.divider()
st.sidebar.subheader("📄 Upload Your Resume")
uploaded_file = st.sidebar.file_uploader("Upload Resume (PDF)", type=["pdf"])

if uploaded_file is not None:
    if st.session_state.get("uploaded_file_name") != uploaded_file.name:
        resume_text = extract_text(uploaded_file)
        st.session_state.resume_text = resume_text
        st.session_state.resume_skills = detect_skills(resume_text)
        st.session_state.candidate_name = detect_name(resume_text)
        st.session_state.uploaded_file_name = uploaded_file.name

# ---------------- MAIN HEADER ----------------
st.title("🚀 CareerPilot AI")
st.write("Your Personal AI Career Partner")
st.write("Find the right job, improve your skills and prepare for interviews.")
st.divider()

# ---------------- RESUME ANALYZER ----------------
if page == "Resume Analyzer":
    st.header("📄 AI Resume Analyzer")
    if st.session_state.resume_text:
        st.success("Resume uploaded successfully!")
        st.subheader("Candidate Details")
        st.write("**Name:**", st.session_state.candidate_name)
        st.subheader("Skills Detected")
        if st.session_state.resume_skills:
            st.write(", ".join(st.session_state.resume_skills))
        else:
            st.warning("No skills detected.")
        st.subheader("Resume Text Preview")
        st.text_area("Extracted Resume Content", st.session_state.resume_text, height=250)
    else:
        st.info("Please upload your resume PDF from the left side of the app.")

# ---------------- CAREER SKILL MATCHING ----------------
elif page == "Career Skill Matching":
    st.header("🎯 Career Skill Matching")
    if st.session_state.resume_skills:
        required_skills = CAREER_SKILLS[career_goal]
        matched, missing = match_skills(st.session_state.resume_skills, required_skills)
        score = score_match(matched, required_skills)
        st.subheader(f"Career Goal: {career_goal}")
        st.metric("Career Match Score", f"{score}%")
        st.progress(score / 100)
        st.subheader("✅ Matched Skills")
        st.write(", ".join(matched) if matched else "No matching skills found.")
        st.subheader("📌 Skills to Improve")
        if missing:
            st.write(", ".join(missing))
        else:
            st.success("You have all listed skills!")
        st.caption("This score is based on skill keyword matching, not hiring probability.")
    else:
        st.warning("Please upload your resume first.")

# ---------------- JOB DESCRIPTION MATCHING ----------------
elif page == "Job Description Matching":
    st.header("💼 Job Description Matching")
    job_description = st.text_area(
        "Paste Job Description Here", height=200,
        placeholder="Paste the job requirements here..."
    )
    if st.button("Check Job Match"):
        if not st.session_state.resume_skills:
            st.warning("Please upload your resume first.")
        elif not job_description.strip():
            st.warning("Please paste a job description.")
        else:
            required_skills = [
                skill for skill in ALL_SKILLS
                if skill.lower() in job_description.lower()
            ]
            matched, missing = match_skills(st.session_state.resume_skills, required_skills)
            score = score_match(matched, required_skills)
            st.metric("Job Match Score", f"{score}%")
            st.progress(score / 100)
            st.subheader("✅ Matching Skills")
            st.write(", ".join(matched) if matched else "No matching skills.")
            st.subheader("📌 Missing Skills")
            st.write(", ".join(missing) if missing else "No missing skills.")
            st.caption("This is a keyword-based estimate, not a prediction of selection.")

# ---------------- RESUME IMPROVEMENT ----------------
elif page == "Resume Improvement":
    st.header("✨ Resume Improvement Suggestions")
    if st.session_state.resume_text:
        skills = st.session_state.resume_skills
        st.subheader("Suggestions for Your Resume")
        if "Excel" not in skills:
            st.write("- Add Excel skills if you know Excel.")
        if "SQL" not in skills:
            st.write("- Add SQL skills if you have database knowledge.")
        if "Power BI" not in skills:
            st.write("- Add Power BI if you have dashboard experience.")
        if "Python" not in skills:
            st.write("- Add Python if you know Python programming.")
        st.write("- Mention your projects with tools and technologies.")
        st.write("- Add measurable results wherever possible.")
        st.write("- Keep your resume clear and easy to read.")
        st.write("- Use bullet points to describe internship work.")
    else:
        st.warning("Please upload your resume first.")

# ---------------- PROFESSIONAL SUMMARY ----------------
elif page == "Professional Summary":
    st.header("📝 Professional Summary")
    if st.session_state.resume_text:
        if career_goal == "Data Analyst":
            summary = (
                "B.Sc. Data Science graduate with knowledge of Python, SQL, "
                "Excel and Power BI. Interested in data analysis, data cleaning "
                "and visualization. Eager to learn new technologies and start "
                "a career as a Data Analyst."
            )
        elif career_goal == "Data Scientist":
            summary = (
                "B.Sc. Data Science graduate with knowledge of Python, SQL "
                "and Machine Learning. Interested in data analysis, model "
                "building and solving real-world problems."
            )
        elif career_goal == "Python Developer":
            summary = (
                "B.Sc. Data Science graduate with knowledge of Python and SQL. "
                "Interested in programming, problem-solving and developing "
                "practical applications."
            )
        else:
            summary = (
                "B.Sc. Data Science graduate with knowledge of Excel, SQL, "
                "Power BI and data analysis. Interested in understanding "
                "business requirements and supporting data-driven decisions."
            )
        st.text_area("Your Professional Summary", summary, height=150)
        if st.button("Copy Summary"):
            st.code(summary)
    else:
        st.warning("Please upload your resume first.")

# ---------------- ATS KEYWORDS ----------------
elif page == "ATS Keywords":
    st.header("🔑 ATS Keywords")
    if st.session_state.resume_text:
        required_skills = CAREER_SKILLS[career_goal]
        st.write("Suggested keywords for", career_goal)
        for skill in required_skills:
            if skill in st.session_state.resume_skills:
                st.success("✓ " + skill)
            else:
                st.write("○ " + skill)
        st.caption("Add only the skills you genuinely know or have used.")
    else:
        st.warning("Please upload your resume first.")

# ---------------- LEARNING ROADMAP ----------------
elif page == "Learning Roadmap":
    st.header("📚 Personal Learning Roadmap")
    roadmaps = {
        "Data Analyst": [
            "Excel - formulas, Pivot Tables and charts",
            "SQL - SELECT, WHERE, GROUP BY and JOIN",
            "Python - basics, Pandas and NumPy",
            "Statistics - mean, median and mode",
            "Power BI - reports and dashboards",
            "Projects - complete one end-to-end data analysis project"
        ],
        "Data Scientist": [
            "Python programming basics", "Statistics and probability",
            "Pandas and NumPy", "Data visualization",
            "Machine Learning algorithms", "Build and explain ML projects"
        ],
        "Python Developer": [
            "Python basics and data structures", "Functions and OOP concepts",
            "Exception handling and file handling", "SQL and database basics",
            "Build Python applications", "Practice coding problems"
        ],
        "Business Analyst": [
            "Excel and Pivot Tables", "SQL basics",
            "Business analysis fundamentals", "Requirement gathering",
            "Power BI dashboards", "Practice business case studies"
        ]
    }
    st.subheader(f"Your {career_goal} Roadmap")
    for i, topic in enumerate(roadmaps[career_goal], start=1):
        st.write(f"**Step {i}:** {topic}")

# ---------------- AI INTERVIEW COACH ----------------
elif page == "AI Interview Coach":
    st.header("🎤 AI Interview Coach")
    st.write(f"Practice interview questions for **{career_goal}**.")
    questions = INTERVIEW_QUESTIONS[career_goal]
    total_questions = len(questions)
    current_index = st.session_state.interview_index

    if current_index >= total_questions:
        st.success("🎉 Interview Completed!")
        st.write(f"You completed all {total_questions} questions.")
        if st.button("🔄 Restart Interview"):
            st.session_state.interview_index = 0
            st.session_state.interview_feedback = {}
            st.rerun()
    else:
        current_question = questions[current_index]
        st.progress((current_index + 1) / total_questions)
        st.write(f"**Question {current_index + 1} of {total_questions}**")
        st.subheader(current_question["question"])
        with st.expander("💡 View Sample Answer"):
            st.write(current_question["answer"])

        answer_key = f"answer_{career_goal}_{current_index}"
        user_answer = st.text_area(
            "Type your answer here:", key=answer_key, height=150,
            placeholder="Write your interview answer here..."
        )
        col1, col2 = st.columns(2)
        with col1:
            check_clicked = st.button("✅ Check My Answer", use_container_width=True)
        with col2:
            next_clicked = st.button("➡️ Next Question", use_container_width=True)

        if check_clicked:
            if not user_answer.strip():
                st.warning("Please type your answer first.")
            else:
                answer_lower = user_answer.lower()
                keywords = current_question["keywords"]
                matched_keywords = [
                    word for word in keywords if word.lower() in answer_lower
                ]
                keyword_score = int((len(matched_keywords) / len(keywords)) * 100)
                if len(user_answer.split()) < 5:
                    keyword_score = min(keyword_score, 30)
                st.session_state.interview_feedback[current_index] = {
                    "score": keyword_score,
                    "matched": matched_keywords,
                    "total": len(keywords)
                }

        if current_index in st.session_state.interview_feedback:
            feedback = st.session_state.interview_feedback[current_index]
            st.subheader("📊 Your Answer Feedback")
            st.metric("Answer Score", f"{feedback['score']}%")
            st.write(f"Matched keywords: {feedback['matched']}")
            if feedback["score"] >= 70:
                st.success("Good answer! Keep practicing.")
            elif feedback["score"] >= 40:
                st.info("Good attempt. Try adding more important points.")
            else:
                st.warning("Try again. Read the sample answer and improve your answer.")

        if next_clicked:
            st.session_state.interview_index += 1
            st.rerun()

    st.caption(
        "Note: Answer feedback is based on keyword matching and answer length. "
        "It is a practice tool, not a real AI interview evaluation."
    )

# ---------------- AI JOB FINDER ----------------
elif page == "AI Job Finder":
    st.header("🔎 AI Job Finder")
    st.write("Search for fresher and entry-level jobs on popular job portals.")

    job_role = st.selectbox(
        "Select Job Role",
        [
            "Data Analyst",
            "Junior Data Analyst",
            "MIS Executive",
            "Business Analyst",
            "Power BI Developer",
            "Python Developer",
            "Data Science Fresher",
            "Machine Learning Intern"
        ]
    )

    job_location = st.selectbox(
        "Select Location",
        ["Pune", "Remote", "Mumbai", "Bangalore", "Hyderabad", "Ahmedabad", "Any location in India"]
    )

    experience = st.selectbox(
        "Select Experience",
        ["Fresher", "0-1 Year", "1-2 Years"]
    )

    if st.button("🔍 Search Jobs", use_container_width=True):
        search_terms = f"{job_role} {experience}"
        if job_location == "Remote":
            search_location = "India"
            search_terms += " remote"
        elif job_location == "Any location in India":
            search_location = "India"
        else:
            search_location = job_location

        encoded_keywords = quote_plus(search_terms)
        encoded_location = quote_plus(search_location)
        naukri_location = search_location.lower().replace(" ", "-")
        naukri_role = job_role.lower().replace(" ", "-")

        linkedin_url = (
            "https://www.linkedin.com/jobs/search/?keywords="
            + encoded_keywords + "&location=" + encoded_location
        )
        indeed_url = (
            "https://in.indeed.com/jobs?q=" + encoded_keywords
            + "&l=" + encoded_location
        )
        naukri_url = (
            "https://www.naukri.com/" + naukri_role
            + "-jobs-in-" + naukri_location
        )

        st.success("Your job search links are ready!")
        st.subheader("Search on Job Portals")
        st.markdown(f"🔹 **Naukri:** [Find {job_role} jobs on Naukri]({naukri_url})")
        st.markdown(f"🔹 **LinkedIn:** [Find {job_role} jobs on LinkedIn]({linkedin_url})")
        st.markdown(f"🔹 **Indeed:** [Find {job_role} jobs on Indeed]({indeed_url})")

        st.info(
            "These links open job-portal search results. Check each listing's "
            "date, company name, location, experience requirement and salary "
            "before applying. Never pay money to get a job or interview."
        )

    st.caption(
        "Tip: Try Data Analyst, Junior Data Analyst and MIS Executive searches "
        "separately to find more entry-level opportunities."
    )
