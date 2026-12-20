SUPERMART GROCERY SALES ANALYTICS — RUNNING APPLICATION

This is a Python Streamlit web application built from the CSV dataset supplied by the student and aligned with the four objectives in the SapphireIQ brief.

REQUIREMENTS
- Windows 10 or Windows 11
- Python 3.10 or newer (64-bit recommended)
- Internet connection for installing the required Python libraries the first time

RUN THE PROJECT
1. Download the ZIP and extract it (do not run it from inside the ZIP preview).
2. Open the extracted folder named Supermart_Grocery_Sales_Running_Project.
3. Double-click RUN_PROJECT.bat.
4. Wait for the package installation to finish.
5. Streamlit will start the local web application. If Chrome does not open automatically, open the Local URL shown in the black terminal window. It is normally http://localhost:8501.
6. Keep the black terminal window open while using the dashboard.
7. To stop the application, click the terminal window and press Ctrl+C.

FILES
- app.py: complete application source code
- Supermart_Grocery_Sales.csv: the supplied dataset
- requirements.txt: Python libraries needed
- RUN_PROJECT.bat: Windows launcher

FEATURES
- KPI cards: sales, profit, unique orders, average discount, profit margin
- Date, category, region, state and city filters
- Monthly and yearly sales trends
- Category and sub-category sales/profit analysis
- Discount versus profit scatter plot and discount-band comparison
- Region and city analysis
- Filtered transaction table and CSV export

DATA NOTES
- Dates are interpreted as DD-MM-YYYY, matching the supplied file.
- The CSV has 9,994 records and no missing values in the supplied columns.
- State contains only Tamil Nadu; state-to-state comparisons are not supported by this dataset.
- North has only one record; interpret its regional total with caution.
- There is no product name or SKU field, so product analysis is at category/sub-category level.
- Discount/profit correlation is descriptive and does not establish causation.

If installation fails, check the internet connection and Python installation. The project libraries must be installed before the first run.
