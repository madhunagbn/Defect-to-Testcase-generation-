import time
import customtkinter
import tkinter as tk
from utils import veronica as util
from utils import jira_lasso as jira
from utils import variables as config
from utils.logger import setup_logger
from utils import veronica as util

# Set up logger for this module with a random log name
logger = setup_logger(__name__)

# Define app appearance mode
customtkinter.set_appearance_mode("System")  # Modes: "System" (standard), "Dark", "Light"
customtkinter.set_default_color_theme("blue")  # Themes: "blue" (standard), "green", "dark-blue")


class App(customtkinter.CTk):
    def __init__(self):
        super().__init__()
        # configure window
        self.title("Nexis - LLM Driven Bug To TC Tool")
        self.geometry(f"{490}x{550}")
        
        logger.info("Tkinter app is started and displayed for getting user input.")

        # configure grid layout (1x1)
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # Create single frame for all content
        self.main_frame = customtkinter.CTkFrame(self, corner_radius=15)  # Applying border style
        self.main_frame.grid(row=0, column=0, padx=20, pady=20, sticky="nsew")
        self.main_frame.grid_columnconfigure(0, weight=1)
        self.main_frame.grid_rowconfigure(7, weight=1)

        # Nexis label at the top
        self.logo_label = customtkinter.CTkLabel(self.main_frame, text="Nexis", font=customtkinter.CTkFont(size=20, weight="bold"))
        self.logo_label.grid(row=0, column=0, padx=20, pady=(20, 10))
        
        self.model_label = customtkinter.CTkLabel(self.main_frame, text="LLM Model:", anchor="w")
        self.model_label.grid(row=1, column=0, padx=20, pady=(10, 0))
        
        # Main content widgets
        self.combobox_1 = customtkinter.CTkOptionMenu(self.main_frame, values=["Claude 3 Haiku", "Claude 3 Sonnet"], width=200)
        self.combobox_1.grid(row=2, column=0, padx=20, pady=(10, 10))

        # Toggle switch button for advanced analysis prompt
        self.analyse_full_bug_report_flag = customtkinter.CTkSwitch(master=self.main_frame, text="Analyze Full Bug Report:", command=self.switch_advanced_analysis)
        self.analyse_full_bug_report_flag.grid(row=3, column=0, padx=(0, 30), pady=(10, 10))
        self.analyse_full_bug_report_status = customtkinter.CTkLabel(self.main_frame, text="OFF")  # Status label for switch
        self.analyse_full_bug_report_status.grid(row=3, column=0, padx=(10, 110), pady=(10, 10), sticky="e", ipadx=0)
        
        # Adding tooltip for advanced analysis prompt toggle button
        self.create_tooltip(self.analyse_full_bug_report_flag, "Toggle this ON to analyze the entire bug report, including Notes, Workaround, and additional details, for generating test cases.\nBy default, only Bug Summary, Test Steps, Expected and Actual Results are used.")
        
        # Toggle switch for "Upload Cases To TestRail"
        self.case_upload_flag = customtkinter.CTkSwitch(master=self.main_frame, text="Add Cases To TestRail:", command=self.update_case_status)
        self.case_upload_flag.grid(row=4, column=0, padx=(0, 39), pady=(10, 10))
        self.case_upload_status = customtkinter.CTkLabel(self.main_frame, text="OFF")  # Status label for switch
        self.case_upload_status.grid(row=4, column=0, padx=(10, 110), pady=(10, 10), sticky="e", ipadx=0)

        # Adding tooltip for "Upload Cases To TestRail"
        self.create_tooltip(self.case_upload_flag, "Toggle this ON to automatically upload the generated test cases to TestRail.")
        
        # Toggle switch for "Upload Label & Comment"
        self.label_comment_upload_flag = customtkinter.CTkSwitch(master=self.main_frame, text="Add Label & Comment:", command=self.update_label_status)
        self.label_comment_upload_flag.grid(row=5, column=0, padx=(0, 39), pady=(10, 10))
        self.label_comment_status = customtkinter.CTkLabel(self.main_frame, text="OFF")  # Status label for switch
        self.label_comment_status.grid(row=5, column=0, padx=(10, 110), pady=(10, 10), sticky="e", ipadx=0)

        # Adding tooltip for "Upload Label & Comment"
        self.create_tooltip(self.label_comment_upload_flag, "Toggle this ON to add a label and comment the case ID back on the Jira issue.")
        
        # Input entry field for Jira filter
        self.entry = customtkinter.CTkEntry(self.main_frame, placeholder_text="Enter Jira Filter Here...")
        self.entry.grid(row=6, column=0, padx=20, pady=(10, 10), sticky="nsew")
        
        # Run button
        self.main_button_1 = customtkinter.CTkButton(master=self.main_frame, text="Convert Bugs To Cases", fg_color="dodger blue", text_color=("Gray10", "#DCE4EE"), command=self.run_button_clicked)
        self.main_button_1.grid(row=7, column=0, padx=20, pady=(10, 10), sticky="nsew")

        # Appearance mode selection at the bottom
        self.appearance_mode_label = customtkinter.CTkLabel(self.main_frame, text="Appearance Mode:", anchor="w")
        self.appearance_mode_label.grid(row=8, column=0, padx=20, pady=(10, 0))
        self.appearance_mode_optionmenu = customtkinter.CTkOptionMenu(self.main_frame, values=["Light", "Dark", "System"], command=self.change_appearance_mode_event)
        self.appearance_mode_optionmenu.grid(row=9, column=0, padx=20, pady=(10, 10))
        self.appearance_mode_optionmenu.set("System")

    def change_appearance_mode_event(self, new_appearance_mode: str):
        customtkinter.set_appearance_mode(new_appearance_mode)

    def switch_advanced_analysis(self):
        # Update label based on switch status
        if self.analyse_full_bug_report_flag.get() == 1:
            self.analyse_full_bug_report_status.configure(text="ON")
        else:
            self.analyse_full_bug_report_status.configure(text="OFF")
    
    def update_case_status(self):
        # Update label based on switch status
        if self.case_upload_flag.get() == 1:
            self.case_upload_status.configure(text="ON")
        else:
            self.case_upload_status.configure(text="OFF")

    def update_label_status(self):
        # Update label based on switch status
        if self.label_comment_upload_flag.get() == 1:
            self.label_comment_status.configure(text="ON")
        else:
            self.label_comment_status.configure(text="OFF")

    def create_tooltip(self, widget, text):
        tooltip = None

        def on_enter(event):
            nonlocal tooltip
            tooltip = tk.Toplevel(self, bg="lightyellow")
            tooltip.wm_overrideredirect(True)  # Removes window border
            tooltip.wm_geometry(f"+{event.x_root + 10}+{event.y_root + 10}")  # Positioning the tooltip
            label = tk.Label(tooltip, text=text, bg="lightyellow", relief="solid", borderwidth=1, font=("Arial", 10))
            label.pack()

        def on_leave(event):
            nonlocal tooltip
            if tooltip:
                tooltip.destroy()
                tooltip = None

        widget.bind("<Enter>", on_enter)
        widget.bind("<Leave>", on_leave)

    
    def run_button_clicked(self):
        logger.info("Run button is clicked and program started to execute.")
        
        # overwrite local jira filter value with user given jira filter
        jira_filter = self.entry.get()
        if jira_filter != '':
            config.JIRA_FILTER = jira_filter
            logger.info(f"User Input: Jira filter is given by user. Hence, overwriting the original filter with {jira_filter}.")
        else:
            logger.info(f"User Input: Jira filter is not given by user. Hence, keeping the original filter {config.JIRA_FILTER}.")

        
        # select prompt file based on advanced analysis toggle button
        config.analyse_full_bug_report_flag = True if self.analyse_full_bug_report_flag.get() == 1 else False
        logger.info(f"User Input: User wants the analyse full bug report - {config.analyse_full_bug_report_flag}.")
        
        # Set testrail config flag to user requirements
        config.add_testcase_to_testrail_flag = True if self.case_upload_flag.get() == 1 else False
        logger.info(f"User Input: User wants the testcases to be added to Testrail - {config.add_testcase_to_testrail_flag}.")
        
        # Set add label/comment to jira config flag to user requirements
        config.add_jira_label_comment_flag = True if self.label_comment_upload_flag.get() == 1 else False
        logger.info(f"User Input: User wants to add label/comment to Jira - {config.add_jira_label_comment_flag}.")
        
        # map the user selected model
        selected_model = self.combobox_1.get()
        if selected_model == "Claude 3.5 Sonnet":
            logger.info(f"User Input: {selected_model} was selected by user.")
            config.BEDROCK_MODEL = config.SONNET_MODEL
        else:
            # map haiku by default
            logger.info(f"User Input: {selected_model} was selected by user.")
            config.BEDROCK_MODEL = config.HAIKU_MODEL
        
        # Retrieve JIRA issue IDs based on the provided filter
        jira.get_jira_keys()

        # Generate test cases based on JIRA issues retrieved from a specified filter
        util.generate_testcase_from_jira()
        
        logger.info(f'Successfully generated {config.total_jira} test cases from {config.total_jira} fixed exploratory bugs and written them to the {config.output_testcase_file} file.')
            
        # Upload created testcases from excel file to testrail
        if config.add_testcase_to_testrail_flag == True:
            util.testrail_integration_ops()
        elif config.add_testcase_to_testrail_flag == False:
            logger.critical(f'Testrail integration flag is set to {config.add_testcase_to_testrail_flag}. Hence, skipping this function.')

        # Quit the tkinter ui window app
        self.quit()

if __name__ == "__main__":
    
    # Record the start time
    start_time = time.time()
    
    # Run the tKinter UI app
    app = App()
    app.mainloop()
    
    # Record the end time
    end_time = time.time()

    # Program time calculation
    util.execution_time_cal(start_time, end_time)