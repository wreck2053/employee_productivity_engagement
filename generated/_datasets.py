import pandas as pd
import random
import numpy as np
from faker import Faker
from datetime import datetime, timedelta

# Setup
fake = Faker()
random.seed(42)
np.random.seed(42)

# Parameters
num_employees = 200
start_date = datetime(2025, 1, 1)
end_date = start_date + timedelta(days=179)  # 180 days total
date_range = pd.date_range(start_date, end_date)

print("🔧 Initializing employee dataset...")

# Define realistic department-role mappings
dept_role_map = {
    "Engineering": [
        "Software Engineer",
    ],
    "HR": [
        "HR Manager",
    ],
    "Marketing": [
        "Marketing Coordinator",
    ],
    "Sales": [
        "Sales Executive",
    ],
    "Finance": [
        "Financial Analyst",
    ],
}

departments = list(dept_role_map.keys())

# Generate unique names
names = set()
while len(names) < num_employees:
    name = f"{fake.first_name()} {fake.last_name()}"
    names.add(name)
names = list(names)

# Create employees
employees_data = []
for i in range(1, num_employees + 1):
    department = random.choice(departments)
    role = random.choice(dept_role_map[department])
    name = names[i - 1]
    employees_data.append(
        {
            "employee_id": f"E{str(i).zfill(3)}",
            "name": name,
            "department": department,
            "role": role,
        }
    )

employees = pd.DataFrame(employees_data)

print(f"✅ Generated {len(employees)} employees with names, roles, and departments.")

# Generate fixed project assignments per employee
project_codes = [f"P{str(i).zfill(3)}" for i in range(1, 11)]  # more projects
employee_projects = []

print("📌 Assigning 2 fixed projects (90 days each) to every employee...")

mid_point = start_date + timedelta(days=89)
end_point = end_date  # already 180 days total

for _, emp in employees.iterrows():
    first_project = random.choice(project_codes)
    second_project = random.choice(
        [p for p in project_codes if p != first_project]
    )  # different project

    employee_projects.append(
        {
            "employee_id": emp["employee_id"],
            "project_code": first_project,
            "start_date": start_date,
            "end_date": mid_point,
        }
    )
    employee_projects.append(
        {
            "employee_id": emp["employee_id"],
            "project_code": second_project,
            "start_date": mid_point + timedelta(days=1),
            "end_date": end_point,
        }
    )

project_schedule_df = pd.DataFrame(employee_projects)
print(f"✅ Assigned 2 fixed-duration projects to {len(employees)} employees.")
print(f"📊 Total project assignment records: {len(project_schedule_df)}")


# Generate project metadata with client names
print("📂 Creating project metadata with client names...")
project_names = [
    "Internal Tools Revamp",
    "Customer Data Pipeline",
    "Cloud Cost Optimization",
    "HR Analytics Dashboard",
    "AI Chatbot Implementation",
    "Real-Time Sales Tracker",
    "Marketing Automation Suite",
    "Employee Engagement Platform",
    "Security Compliance Project",
    "Mobile App Redesign",
]

# Use real client names
client_names = [
    "Google",
    "Amazon",
    "Microsoft",
    "Meta",
    "Netflix",
    "Apple",
    "BMW",
    "Adobe",
    "IBM",
    "Oracle",
]

# Create project metadata
project_meta = []
for i, code in enumerate(project_codes):
    project_meta.append(
        {
            "project_code": code,
            "project_name": project_names[i],
            "client_name": client_names[i],
        }
    )

project_meta_df = pd.DataFrame(project_meta)
print("✅ Created project metadata with real client names.")

# Create a mapping from project_code to client_name for easy lookup
project_to_client = {
    row["project_code"]: row["client_name"] for _, row in project_meta_df.iterrows()
}

# Generate attendance with client-based bias
print("🕒 Generating attendance records...")

# Define attendance bias per client
client_attendance_bias_map = {
    "BMW": [0.95, 0.05, 0],
    "Google": [0.95, 0.05, 0],
    "Adobe": [0.95, 0.05, 0],
    "Oracle": [0.60, 0.40, 0],
    "IBM": [0.60, 0.40, 0],
    "Meta": [0.60, 0.40, 0],
    # Others will get the default
}
default_attendance_prob = [0.80, 0.20, 0]

attendance_data = []

for _, emp in employees.iterrows():
    emp_id = emp["employee_id"]

    for day in date_range:
        # Find the project assignment for this employee on this day
        active_project = project_schedule_df[
            (project_schedule_df["employee_id"] == emp_id)
            & (project_schedule_df["start_date"] <= day)
            & (project_schedule_df["end_date"] >= day)
        ]

        if not active_project.empty:
            project_code = active_project.iloc[0]["project_code"]
            client = project_to_client.get(project_code, "Unknown")

            # Get attendance probabilities based on client
            probs = client_attendance_bias_map.get(client, default_attendance_prob)

            status = np.random.choice(["present", "absent", "leave"], p=probs)
            attendance_data.append(
                {
                    "employee_id": emp_id,
                    "date": day,
                    "attendance_status": status,
                }
            )

attendance_df = pd.DataFrame(attendance_data)
print(f"✅ Generated {len(attendance_df)} attendance records.")


# Generate timesheets (based on project schedule)
print("🗂️ Generating timesheet entries for present days...")

timesheet_data = []
task_types = [
    "development",
    "testing",
    "admin",
    "support",
    "documentation",
    "meetings",
    "research",
    "training",
    "code review",
    "planning",
]

for _, row in attendance_df.iterrows():
    if row["attendance_status"] == "present":
        emp_id = row["employee_id"]
        work_day = row["date"]

        # Look up current project based on date
        proj_row = project_schedule_df[
            (project_schedule_df["employee_id"] == emp_id)
            & (project_schedule_df["start_date"] <= work_day)
            & (project_schedule_df["end_date"] >= work_day)
        ]

        if not proj_row.empty:
            project_code = proj_row.iloc[0]["project_code"]

            # Smarter working hours logic
            prob = random.random()
            if prob < 0.75:
                hours_logged = round(np.random.normal(9.0, 1.0), 2)
            elif prob < 0.95:
                hours_logged = round(np.random.normal(6.0, 1.0), 2)
            else:
                hours_logged = round(np.random.normal(3.0, 1.0), 2)

            # Clamp hours between 0.5 and 12
            hours_logged = max(1.0, min(hours_logged, 12))

            timesheet_data.append(
                {
                    "employee_id": emp_id,
                    "date": work_day,
                    "project_code": project_code,
                    "task_type": random.choice(task_types),
                    "hours_logged": hours_logged,
                }
            )


timesheets_df = pd.DataFrame(timesheet_data)
print(f"✅ Generated {len(timesheets_df)} timesheet records.")

# Generate biweekly surveys
print("📝 Generating biweekly employee surveys...")

# Mapped feedback samples with associated engagement scores
feedback_score_map = [
    (5, "I feel highly supported by my team."),
    (5, "Leadership communicates clearly and frequently."),
    (5, "I'm proud to be part of this organization."),
    (5, "I find my work meaningful and rewarding."),
    (5, "My work is recognized and appreciated."),
    (5, "The team collaborates efficiently."),
    (5, "I have a good work-life balance."),
    (5, "The tools and resources provided are excellent."),
    (5, "I have opportunities to grow and develop."),
    (5, "The company culture aligns with my values."),
    (4, "I feel supported by my manager most of the time."),
    (4, "Team communication is generally effective."),
    (4, "My workload is manageable."),
    (4, "I am motivated to perform my tasks."),
    (4, "I have access to most tools I need."),
    (4, "The work environment is usually positive."),
    (4, "I feel comfortable sharing ideas."),
    (4, "I sometimes wish for more recognition."),
    (4, "My efforts are mostly appreciated."),
    (4, "I feel challenged in a good way."),
    (3, "Workload varies, sometimes it's overwhelming."),
    (3, "I occasionally struggle with deadlines."),
    (3, "Meetings could be more productive."),
    (3, "There is room for improvement in communication."),
    (3, "I get some feedback, but it's inconsistent."),
    (3, "Some tools feel outdated."),
    (3, "I feel neutral about the work culture."),
    (3, "The pace of work is sometimes too fast."),
    (3, "I am unsure about future growth here."),
    (3, "Team collaboration is average."),
    (2, "I often feel overworked."),
    (2, "There is little recognition for hard work."),
    (2, "I feel disconnected from leadership."),
    (2, "The workload distribution is unfair."),
    (2, "I don't receive enough feedback."),
    (2, "The company doesn't prioritize well-being."),
    (2, "I often have to work overtime."),
    (2, "The tools hinder my productivity."),
    (2, "I rarely feel motivated."),
    (2, "I face frequent distractions."),
    (1, "I feel completely unsupported."),
    (1, "There is a toxic work culture."),
    (1, "I am burned out."),
    (1, "I dread coming to work."),
    (1, "The management is ineffective."),
    (1, "My concerns are ignored."),
    (1, "The workload is unbearable."),
    (1, "I feel stuck in my role."),
    (1, "There is zero recognition."),
    (1, "Communication is non-existent."),
]

# Expand to ~200 samples by paraphrasing
from random import choice

# Generate paraphrased feedback per score group
paraphrased_feedback = []

templates = [
    "{text}",
    "I {verb} {rest}",
    "I have been {verb_past} {rest}",
    "Throughout this period, I {verb} {rest}",
    "I feel that I {verb} {rest}",
    "Overall, I believe {text_lower}",
    "I consistently {verb} {rest}",
    "{text} This has been my experience throughout the review period.",
    "My performance shows that I {verb} {rest}",
    "I would rate myself as someone who {verb} {rest}",
    "In my opinion, I {verb} {rest}",
    "I can confidently say that I {verb} {rest}",
]

verb_map = {
    5: {
        "verb": [
            "excel in",
            "consistently exceed expectations in",
            "go above and beyond in",
            "demonstrate excellence in",
            "thrive in",
            "show exceptional performance in",
        ],
        "past": [
            "excelling in",
            "consistently exceeding expectations in",
            "going above and beyond in",
            "demonstrating excellence in",
            "thriving in",
            "showing exceptional performance in",
        ],
    },
    4: {
        "verb": [
            "perform strongly in",
            "often exceed expectations in",
            "show strong ability in",
            "am above average in",
            "do well in",
            "demonstrate good skills in",
        ],
        "past": [
            "performing strongly in",
            "often exceeding expectations in",
            "showing strong ability in",
            "being above average in",
            "doing well in",
            "demonstrating good skills in",
        ],
    },
    3: {
        "verb": [
            "meet expectations in",
            "perform adequately in",
            "am generally reliable in",
            "deliver acceptable results in",
            "handle reasonably well",
            "maintain steady performance in",
        ],
        "past": [
            "meeting expectations in",
            "performing adequately in",
            "being generally reliable in",
            "delivering acceptable results in",
            "handling reasonably well",
            "maintaining steady performance in",
        ],
    },
    2: {
        "verb": [
            "fall short in",
            "need improvement in",
            "require support with",
            "struggle with",
            "face challenges in",
            "could do better in",
        ],
        "past": [
            "falling short in",
            "needing improvement in",
            "requiring support with",
            "struggling with",
            "facing challenges in",
            "could have done better in",
        ],
    },
    1: {
        "verb": [
            "fail to meet expectations in",
            "show poor performance in",
            "underperform in",
            "lack consistency in",
            "have serious difficulties with",
            "am not meeting standards in",
        ],
        "past": [
            "failing to meet expectations in",
            "showing poor performance in",
            "underperforming in",
            "lacking consistency in",
            "having serious difficulties with",
            "not meeting standards in",
        ],
    },
}

# Create comprehensive paraphrased feedback
for score, base_text in feedback_score_map:
    verbs = verb_map[score]

    # Extract relevant parts for paraphrasing
    key_concepts = []
    if "team" in base_text.lower():
        key_concepts.append("team collaboration")
    if "work" in base_text.lower() and "life" in base_text.lower():
        key_concepts.append("work-life balance")
    if "leadership" in base_text.lower() or "manager" in base_text.lower():
        key_concepts.append("leadership interactions")
    if "communication" in base_text.lower():
        key_concepts.append("communication")
    if "recognition" in base_text.lower():
        key_concepts.append("recognition and appreciation")
    if "tool" in base_text.lower():
        key_concepts.append("tools and resources")
    if "workload" in base_text.lower():
        key_concepts.append("workload management")
    if "culture" in base_text.lower():
        key_concepts.append("company culture")
    if "growth" in base_text.lower() or "develop" in base_text.lower():
        key_concepts.append("professional development")

    # Use first concept found, or default
    rest = key_concepts[0] if key_concepts else "my job responsibilities"

    for _ in range(4):  # Generate 4 variations per base feedback
        template = choice(templates)
        verb_phrase = choice(verbs["verb"])
        verb_past = choice(verbs["past"])

        try:
            variation = template.format(
                text=base_text.strip().rstrip("."),
                text_lower=base_text.strip().rstrip(".").lower(),
                verb=verb_phrase,
                verb_past=verb_past,
                rest=rest,
            ).strip()

            # Ensure proper capitalization and punctuation
            if variation and not variation.endswith("."):
                variation += "."
            if variation:
                variation = variation[0].upper() + variation[1:]

            paraphrased_feedback.append((score, variation))
        except KeyError:
            # If template formatting fails, use original text
            paraphrased_feedback.append((score, base_text))

# Add original feedback to paraphrased collection
paraphrased_feedback.extend(feedback_score_map)

print(f"✅ Generated {len(paraphrased_feedback)} feedback variations.")

# Build survey data with bias based on client projects
print("📝 Generating biweekly employee surveys with client-based bias...")

survey_data = []

# Define score bias per client
client_bias_map = {
    "BMW": [5],
    "Google": [5],
    "Adobe": [5],
    "Oracle": [1],
    "IBM": [1],
    "Meta": [1],
    # Other clients will use full score range (1–5)
}

# Group feedback by score for fast lookup
feedback_by_score = {i: [] for i in range(1, 6)}
for score, text in paraphrased_feedback:
    feedback_by_score[score].append(text)

# Iterate over each survey date and employee
for survey_date in pd.date_range(start=start_date, end=end_date, freq="2W"):
    for _, emp in employees.iterrows():
        if random.random() < 0.95:  # 95% response rate
            emp_id = emp["employee_id"]

            # Get current project assignment for the survey date
            active_proj = project_schedule_df[
                (project_schedule_df["employee_id"] == emp_id)
                & (project_schedule_df["start_date"] <= survey_date)
                & (project_schedule_df["end_date"] >= survey_date)
            ]

            if not active_proj.empty:
                proj_code = active_proj.iloc[0]["project_code"]
                client = project_to_client.get(proj_code, None)

                # Determine score pool based on client bias
                if client in client_bias_map:
                    possible_scores = client_bias_map[client]
                else:
                    possible_scores = [1, 2, 3, 4, 5]

                # Choose score and sample feedback
                score = random.choice(possible_scores)
                feedback_text = random.choice(feedback_by_score[score])

                survey_data.append(
                    {
                        "employee_id": emp_id,
                        "survey_date": survey_date,
                        "engagement_score": score,
                        "feedback_text": feedback_text,
                    }
                )

surveys_df = pd.DataFrame(survey_data)
print(f"✅ Generated {len(surveys_df)} survey responses with client-based score bias.")


# Generate performance reviews
print("📋 Generating performance reviews...")

# Define review periods
review_periods = ["Q1-2025", "Q2-2025", "H1-2025"]

# Define smarter review notes based on score
score_feedback_map = {
    5: [
        "Consistently exceeds expectations in all areas.",
        "Demonstrates outstanding leadership and initiative.",
        "Shows exceptional performance and reliability.",
        "Excels in teamwork and problem-solving.",
        "Continually delivers high-quality work ahead of deadlines.",
        "Proactively identifies and solves complex issues.",
        "Acts as a role model for peers across teams.",
        "Exhibits a strong sense of ownership and accountability.",
        "Frequently goes above and beyond role expectations.",
        "Drives innovation and continuously seeks improvement.",
        "Communicates clearly and influences team success.",
        "Trusted to handle critical and high-impact tasks independently.",
    ],
    4: [
        "Frequently exceeds performance expectations.",
        "Shows strong communication and technical skills.",
        "Very dependable and proactive.",
        "Takes ownership of tasks and meets goals.",
        "Demonstrates solid leadership potential.",
        "Consistently delivers quality work with minimal supervision.",
        "Collaborates well and supports team objectives.",
        "Often contributes helpful suggestions in team discussions.",
        "Responds well to feedback and adapts quickly.",
        "Meets deadlines with consistent quality and focus.",
        "Engaged in work and actively supports team success.",
        "Demonstrates initiative and a willingness to take on new challenges.",
    ],
    3: [
        "Meets expectations in most areas.",
        "Reliable performance with some room for improvement.",
        "Needs occasional guidance on complex tasks.",
        "Good team player but lacks consistency under pressure.",
        "Should focus on improving time management.",
        "Delivers satisfactory results with standard effort.",
        "Adheres to processes but needs to improve adaptability.",
        "Occasionally misses details in deliverables.",
        "Participates in team discussions but rarely takes the lead.",
        "Requires moderate support in planning and execution.",
        "Punctual and dependable but lacks initiative.",
        "Completes assigned tasks but lacks proactive engagement.",
    ],
    2: [
        "Below expectations in several areas.",
        "Requires regular supervision and support.",
        "Struggles with workload prioritization.",
        "Needs to improve communication with peers.",
        "Performance has been inconsistent this period.",
        "Lacks confidence in handling new responsibilities.",
        "Shows limited problem-solving initiative.",
        "Often delays task completion and follow-through.",
        "Needs frequent reminders to stay on track.",
        "Tends to avoid ownership of assigned work.",
        "Improvement needed in meeting quality standards.",
        "Rarely contributes ideas or suggestions in team settings.",
    ],
    1: [
        "Fails to meet basic job expectations.",
        "Lacks initiative and often misses deadlines.",
        "Requires close supervision and follow-ups.",
        "Frequently demonstrates poor communication skills.",
        "Underperforming in key areas of responsibility.",
        "Does not show adequate engagement with tasks.",
        "Struggles significantly with team collaboration.",
        "Lacks attention to detail and accuracy.",
        "Often unaware of project goals or timelines.",
        "Fails to act on feedback or show improvement.",
        "Disrupts team workflow due to unreliability.",
        "Needs a performance improvement plan and close mentoring.",
    ],
}

performance_data = []

for _, emp in employees.iterrows():
    for period in review_periods:
        score = random.randint(1, 5)
        note = random.choice(score_feedback_map[score])

        performance_data.append(
            {
                "employee_id": emp["employee_id"],
                "review_period": period,
                "performance_score": score,
                "review_notes": note,
            }
        )

performance_df = pd.DataFrame(performance_data)
print(
    f"✅ Generated {len(performance_df)} performance reviews for {len(review_periods)} periods."
)


# Save all to CSV
print("💾 Saving all data to CSV files...")

employees.to_csv("./employees.csv", index=False)
project_schedule_df.to_csv("./project_assignments.csv", index=False)
project_meta_df.to_csv("./project_metadata.csv", index=False)
attendance_df.to_csv("./attendance.csv", index=False)
timesheets_df.to_csv("./timesheets.csv", index=False)
surveys_df.to_csv("./surveys.csv", index=False)
performance_df.to_csv("./performance_reviews.csv", index=False)

print("\n🎉 All mock datasets generated and saved successfully!")
