import flet as ft

# 1. Import Database Setup
from models.database import init_db, SessionLocal

# 2. Import Controllers
from controllers.diet_controller import DietController
from controllers.user_controller import UserController
from controllers.log_controller import LogController

# 3. Import Views
from views.home_page import HomeDashboard
from views.add_page import AddPage
from views.user_page import UserPage

class FitnessAppRouter:
    def __init__(self, page: ft.Page, db_session):
        self.page = page
        self.db = db_session
        self.page.title = "PC Fitness & Nutrition Tracker"
        self.page.theme_mode = ft.ThemeMode.DARK
        self.page.padding = 20

        # Initialize Controllers
        self.diet_controller = DietController(db_session=self.db, page=self.page)
        self.user_controller = UserController(db_session=self.db, page=self.page)
        self.log_controller = LogController(db_session=self.db)

        # Initialize Views
        self.home_view = HomeDashboard(user_controller=self.user_controller, log_controller=self.log_controller)
        self.add_view = AddPage(diet_controller=self.diet_controller, log_controller=self.log_controller)
        self.user_view = UserPage(controller=self.user_controller)

        # <-- FIX: Pre-load the dashboard data before it ever hits the screen
        self.home_view.refresh_data()

        self.content_container = ft.Container(
            content=self.home_view, 
            expand=True
        )

        self.page.navigation_bar = ft.NavigationBar(
            selected_index=0,
            on_change=self.route_change,
            destinations=[
                ft.NavigationDestination(icon=ft.icons.HOME_OUTLINED, selected_icon=ft.icons.HOME, label="Dashboard"),
                ft.NavigationDestination(icon=ft.icons.ADD_CIRCLE_OUTLINE, selected_icon=ft.icons.ADD_CIRCLE, label="Add Food"),
                ft.NavigationDestination(icon=ft.icons.PERSON_OUTLINE, selected_icon=ft.icons.PERSON, label="Profile"),
            ]
        )

        self.page.add(self.content_container)

    def route_change(self, e):
        """Swaps the UI content when a bottom tab is clicked."""
        selected_index = e.control.selected_index
        
        if selected_index == 0:
            self.home_view.refresh_data()
            self.content_container.content = self.home_view
        elif selected_index == 1:
            self.content_container.content = self.add_view
        elif selected_index == 2:
            self.content_container.content = self.user_view
            
        # <-- FIX: One single, clean update command to render the new tab
        self.page.update()

def main(page: ft.Page):
    init_db()
    db_session = SessionLocal()
    app = FitnessAppRouter(page, db_session)

if __name__ == "__main__":
    ft.app(target=main)