import customtkinter as ctk
from dashboards.admin_dashboard import AdminDashboard

def main():
    root = ctk.CTk()
    root.withdraw() # Hide the empty root window

    app = AdminDashboard(master=root)
    
    # Close the entire application when the dashboard is closed
    def on_closing():
        app.destroy()
        root.destroy()
        
    app.protocol("WM_DELETE_WINDOW", on_closing)
    
    app.run()
    root.mainloop()

if __name__ == "__main__":
    main()