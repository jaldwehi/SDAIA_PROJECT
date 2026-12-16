# Promise Tracker

**Turn everyday conversations into actionable commitments.**

**SDAIA Project:** [https://github.com/SDAIAAcademy]

---

## Overview

Promise Tracker is an AI-powered application that analyzes conversations and identifies actionable commitments assigned to the user.

It extracts key information, including the commitment category, responsible person, required action, deadline, and condition, helping users track their responsibilities and avoid missing important tasks.

## Key Features

- **Conversation Analysis:** Extracts commitments from Arabic, English, and mixed-language conversations.
- **Commitment Classification:** Identifies eight categories, including clear commitments, pending requests, shared tasks, conditional commitments, and ambiguous cases.
- **Commitment Management:** Save, search, filter, edit, update, and delete commitments.
- **Status Tracking:** Monitor pending, completed, and overdue commitments.
- **Conversation History:** Review previously analyzed conversations and their results.
- **Dashboard:** View commitment statistics and recent activities.

## Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python |
| User Interface | Streamlit |
| AI Model Provider | Google Gemini API |
| Data Storage | JSON |
| Data Processing | Pandas |
| Model Evaluation | Scikit-learn |
| Development Environment | Visual Studio Code |
| Version Control | Git & GitHub |

## Dataset & Evaluation

The project uses a synthetic dataset of **100 conversations**, divided into:

- Development: 70 samples
- Validation: 15 samples
- Test: 15 samples

Final test results:

| Evaluation Metric | Accuracy |
|---|---:|
| Category | 66.67% |
| Owner | 86.67% |
| Deadline | 100% |
| Condition | 93.33% |
| Exact Match | 60.00% |

*Note: Validation results were used during prompt refinement. Test results represent the held-out evaluation set. The action field was excluded from quantitative evaluation because its reference labels were not suitable for exact comparison.*

## Project Structure

```text
Promise_Tracker/
├── app.py
├── requirements.txt
├── .env.example
├── .gitignore
├── src/
│   └── gemini_extractor.py
├── data/
│   └── synthetic_dataset.json
├── tests/
│   ├── test_extractor.py
│   ├── evaluate_model.py
│   └── evaluate_test.py
├── models/
├── docs/
└── .streamlit/
    └── config.toml
```

## Getting Started

### 1. Clone the Repository

```bash
git clone https://github.com/jaldwehi/SDAIA_PROJECT.git
cd SDAIA_PROJECT/Promise_Tracker
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure the API Key

Create a `.env` file in the project directory:

```env
GEMINI_API_KEY=your_api_key_here
```

### 4. Run the Application

```bash
streamlit run app.py
```

## Data & Privacy

The project uses JSON files for local data storage. Personal commitment and conversation-history files are excluded from version control. The repository includes synthetic data for development and evaluation.

## Limitations

- AI-generated results may require human review.
- Evaluation was conducted on a small synthetic dataset.
- Natural-language deadlines are not automatically interpreted in every format.
- Cloud deployment has not been implemented.

## Project Status

**Prototype Completed — Local Application**

Developed as an individual project to explore AI-powered conversation analysis and commitment tracking.
