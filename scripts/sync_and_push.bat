@echo off
setlocal enabledelayedexpansion
cd /d D:\vscode\allsarkarijobs

echo === AllSarkariJobs Local Daily Sync (%date% %time%) ===
git pull --ff-only origin main

set PYTHONPATH=.
set REQUIRE_LIVE_SCRAPE=1
python -m backend.run_daily_update
if errorlevel 1 (
    echo ERROR: Pipeline failed. Aborting push.
    exit /b 1
)

git add portal_data.js sitemap.xml robots.txt index.html detail/ jobs/ admit-card/ admit-cards/ answer-keys/ latest-jobs/ results/ syllabus/
git diff --staged --quiet
if %errorlevel%==0 (
    echo No new notices detected. Everything is already up to date.
    exit /b 0
)

git commit -m "chore(auto-crawl): sync daily recruitment notices & static SEO pages [skip ci]"
git push origin main
git push upstream main
git push origin main:feat/sarkari-portal-pdf-engine
echo === Sync & Deploy Completed ===
