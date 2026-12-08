
import runpy
import traceback
from datetime import datetime

project_path = "/content/drive/MyDrive/Project_5_Carrier_Performance/"

script_path = (
    project_path + "scripts/carrier_analysis_automation.py"
)

log_path = project_path + "reports/automation_log.txt"

try:
    print("Starting automated execution...")

    runpy.run_path(script_path, run_name="__main__")

    with open(log_path, "a") as log_file:
        log_file.write(
            "\\nSUCCESS: Automation completed at "
            + datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            + "\\n"
        )

    print("Automation completed successfully!")

except Exception:
    error_details = traceback.format_exc()

    with open(log_path, "a") as log_file:
        log_file.write(
            "\\nFAILED: Automation stopped at "
            + datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            + "\\n"
        )
        log_file.write(error_details)
        log_file.write("\\n")

    print("Automation failed. Error details saved in the log.")
    raise
