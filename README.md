# 📧 Campaign Funnel Uploader Dashboard

A powerful Streamlit dashboard for analyzing email campaign performance with curriculum/subject tagging capabilities.

## 🚀 Features

- **Multi-Campaign Analysis**: Upload and compare up to 8 campaigns simultaneously
- **Funnel Metrics**: Track Sent → Open → Click conversion rates
- **Curriculum Tagging**: Split users by curriculum vs non-curriculum segments
- **Tag Performance**: See conversion rates by user segments
- **Aggregated Analytics**: Cross-campaign performance analysis
- **Interactive UI**: Easy-to-use file upload interface with real-time updates

## 📊 What You Can Analyze

### Core Metrics
- **Sent**: Total emails sent
- **Open**: Users who opened the email
- **Click**: Users who clicked in the email
- **Open Rate %**: (Opens / Sent) × 100
- **Click Rate %**: (Clicks / Sent) × 100  
- **CTOR %**: Click-to-Open Rate (Clicks / Opens) × 100

### Curriculum Segmentation
- Split all metrics by "Curriculum" vs "non-curriculum" user types
- Compare performance across different user segments
- Identify which curriculum types respond better to campaigns

## 📁 CSV File Requirements

### 1. Sent/Open/Click CSVs
- Must contain a `user_id` column (or `userid`, `id`, `uid`)
- One user ID per row

### 2. Tagging CSV  
- Must contain exactly these columns:
  - `user_id`: User identifier
  - `curriculum_sub_tagging`: Values should be "Curriculum" or "non-curriculum"

### Example CSV Format
```csv
user_id,curriculum_sub_tagging
5b8c6bdf7dedb1001ac81aab,Curriculum
5841918993a366fc46b7e231,non-curriculum
```

## 🎯 How to Use

1. **Upload Campaign Data**: 
   - For each campaign, upload 4 CSV files:
     - 📤 Sent CSV (users who received email)
     - 📧 Open CSV (users who opened email)
     - 🖱️ Click CSV (users who clicked in email)
     - 🏷️ Tagging CSV (user curriculum classification)

2. **View Results**:
   - See overall campaign metrics at the top
   - Review curriculum/subject breakdowns for each campaign
   - Compare performance in the Campaign Overview section
   - Analyze aggregated tag performance across all campaigns

3. **Interpret Data**:
   - Higher CTOR = more engaged audience
   - Compare curriculum vs non-curriculum performance
   - Use insights to optimize future campaigns

## 🛠️ Local Development

### Prerequisites
- Python 3.7+
- pip

### Installation
```bash
pip install -r requirements.txt
```

### Run Locally
```bash
streamlit run app.py
```

The dashboard will be available at `http://localhost:8501`

## 🌐 Deployment

This app is designed to be deployed on [Streamlit Community Cloud](https://docs.streamlit.io/deploy/streamlit-community-cloud/get-started).

### Quick Deploy Steps:
1. Push this repository to GitHub
2. Go to [share.streamlit.io](https://share.streamlit.io)
3. Connect your GitHub account
4. Deploy from your repository

## 📈 Sample Analysis

### Campaign Performance Comparison
```
Campaign    | Sent  | Open | Click | Open% | Click% | CTOR%
Campaign A  | 10000 | 2100 | 420   | 21.0  | 4.2    | 20.0
Campaign B  | 8000  | 2400 | 360   | 30.0  | 4.5    | 15.0
```

### Curriculum Segmentation Results
```
Tag           | Sent | Open | Click | Open% | Click% | CTOR%
Curriculum    | 5000 | 1200 | 300   | 24.0  | 6.0    | 25.0
non-curriculum| 3000 | 600  | 120   | 20.0  | 4.0    | 20.0
```

## 🔧 Technical Details

- **Framework**: Streamlit 1.49+
- **Data Processing**: Pandas
- **File Support**: CSV uploads
- **Responsive Design**: Works on desktop and mobile
- **Real-time Updates**: Instant recalculation on file upload

## 💡 Tips for Best Results

1. **Data Quality**: Ensure user IDs are consistent across all CSV files
2. **File Size**: Large files (>100MB) may take longer to process
3. **Column Names**: Use standard column names (`user_id`, `curriculum_sub_tagging`)
4. **Data Validation**: Check warnings for untagged users or missing data

## 🆘 Troubleshooting

- **No results showing**: Check that CSV files have the correct column names
- **Untagged users warning**: Some users in sent list don't have tagging data
- **Performance issues**: Try with smaller sample datasets first

---

Built with ❤️ using Streamlit 