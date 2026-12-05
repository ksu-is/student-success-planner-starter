
import os
import json
import shutil
from datetime import datetime, timedelta


class StudentPlanner:
    def __init__(self, data_file='student_data.json'):
        self.data_file = data_file
        self.tasks = self.load_data()

    def load_data(self):
        if not os.path.exists(self.data_file):
            print("No saved data found. Starting with an empty task list.")
            return []

        try:
            with open(self.data_file, 'r', encoding='utf-8') as file:
                content = file.read()

                if not content.strip():
                    print("The data file is empty. Starting with an empty task list.")
                    return []

                tasks = json.loads(content)

                if not isinstance(tasks, list):
                    print("Warning: The data file format is invalid.")
                    return []

                for task in tasks:
                    task.setdefault('course', 'Uncategorized')

                print(f"Successfully loaded {len(tasks)} task(s).")
                return tasks

        except json.JSONDecodeError:
            print("Warning: The data file contains invalid JSON.")

            backup_file = self.data_file + '.backup'

            if os.path.exists(backup_file):
                timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                backup_file = self.data_file + f'.{timestamp}.backup'

            try:
                shutil.copy2(self.data_file, backup_file)
                print(f"A backup of the damaged file was created: {backup_file}")
            except OSError:
                print("Could not create a backup of the damaged file.")

            print("Starting with an empty task list.")
            return []

        except OSError as error:
            print(f"Error loading data: {error}")
            return []

    def save_data(self):
        temporary_file = self.data_file + '.tmp'

        try:
            with open(temporary_file, 'w', encoding='utf-8') as file:
                json.dump(self.tasks, file, indent=4, ensure_ascii=False)

            os.replace(temporary_file, self.data_file)
            print("Data saved successfully.")
            return True

        except (OSError, TypeError) as error:
            print(f"Error saving data: {error}")

            if os.path.exists(temporary_file):
                try:
                    os.remove(temporary_file)
                except OSError:
                    pass

            return False

    def add_task(self, title, deadline_str, description='',
                 priority='Low', course='Uncategorized'):
        title = title.strip()
        deadline_str = deadline_str.strip()
        course = course.strip() or 'Uncategorized'

        if not title:
            print("Error: Task title cannot be empty.")
            return False

        try:
            datetime.strptime(deadline_str, '%Y-%m-%d %H:%M')
        except ValueError:
            print("Error: Please enter the deadline in YYYY-MM-DD HH:MM format.")
            return False

        if priority not in ['Low', 'Medium', 'High']:
            priority = 'Low'

        task = {
            'title': title,
            'deadline': deadline_str,
            'description': description.strip(),
            'priority': priority,
            'course': course
        }

        self.tasks.append(task)
        self.save_data()
        print(f"Task '{title}' added successfully.")
        return True

    def list_tasks(self):
        if not self.tasks:
            print("\nNo tasks found.")
        else:
            print("\n" + "=" * 45)
            print("              STUDENT TASK LIST")
            print("=" * 45)

            for idx, task in enumerate(self.tasks, start=1):
                print(f"\nTask #{idx}")
                print("-" * 35)
                print(f"Title:       {task['title']}")
                print(f"Course:      {task.get('course', 'Uncategorized')}")
                print(f"Deadline:    {task['deadline']}")
                print(f"Priority:    {task['priority']}")
                print(f"Description: {task['description']}")

            print("\n" + "=" * 45)
            print(f"Total tasks: {len(self.tasks)}")

    def remove_task(self, index):
        if 1 <= index <= len(self.tasks):
            removed_task = self.tasks.pop(index - 1)
            print(f"Removed task: {removed_task['title']}")
            self.save_data()
        else:
            print("Invalid task index.")

    def upcoming_tasks(self, days=7):
        now = datetime.now()
        deadline_limit = now + timedelta(days=days)
        upcoming = []

        for task in self.tasks:
            deadline = datetime.strptime(
                task['deadline'], '%Y-%m-%d %H:%M'
            )

            if now <= deadline <= deadline_limit:
                upcoming.append(task)

        if not upcoming:
            print(f"No upcoming tasks in the next {days} days.")
        else:
            print(f"\nUpcoming tasks in the next {days} days:")

            for task in upcoming:
                print(
                    f"{task['title']} - Course: "
                    f"{task.get('course', 'Uncategorized')} "
                    f"- Deadline: {task['deadline']} "
                    f"- Priority: {task['priority']} "
                    f"- Description: {task['description']}"
                )

    def overdue_tasks(self):
        now = datetime.now()
        overdue = []

        for task in self.tasks:
            deadline = datetime.strptime(
                task['deadline'], '%Y-%m-%d %H:%M'
            )

            if deadline < now:
                overdue.append((task, now - deadline))

        if not overdue:
            print("\nNo overdue tasks. Great job staying on schedule!")
        else:
            print("\n" + "=" * 45)
            print("              OVERDUE TASKS")
            print("=" * 45)

            for idx, (task, overdue_time) in enumerate(overdue, start=1):
                days_late = overdue_time.days
                hours_late = overdue_time.seconds // 3600

                print(f"\nOverdue Task #{idx}")
                print("-" * 35)
                print(f"Title:       {task['title']}")
                print(f"Course:      {task.get('course', 'Uncategorized')}")
                print(f"Deadline:    {task['deadline']}")
                print(f"Overdue by:  {days_late} days and {hours_late} hours")
                print(f"Priority:    {task['priority']}")
                print(f"Description: {task['description']}")

            print("\n" + "=" * 45)
            print(f"Total overdue tasks: {len(overdue)}")

    def edit_task(self, index, title=None, deadline=None,
                  description=None, priority=None, course=None):

        if not 1 <= index <= len(self.tasks):
            print("Invalid task index.")
            return

        task = self.tasks[index - 1]

        if title and title.strip():
            task['title'] = title.strip()

        if deadline and deadline.strip():
            try:
                datetime.strptime(deadline, '%Y-%m-%d %H:%M')
                task['deadline'] = deadline.strip()
            except ValueError:
                print("Invalid deadline format. Keeping the original deadline.")
                return

        if description is not None and description.strip():
            task['description'] = description.strip()

        if priority:
            if priority in ['Low', 'Medium', 'High']:
                task['priority'] = priority
            else:
                print("Invalid priority. Keeping the original priority.")

        if course is not None and course.strip():
            task['course'] = course.strip()

        self.save_data()
        print(f"Task updated successfully: {task['title']}")

    def prioritize_tasks(self):
        priority_order = {
            'High': 1,
            'Medium': 2,
            'Low': 3
        }

        self.tasks.sort(
            key=lambda task: (
                priority_order.get(task['priority'], 4),
                datetime.strptime(
                    task['deadline'], '%Y-%m-%d %H:%M'
                )
            )
        )

        self.save_data()

        print("\nTasks have been prioritized successfully.")
        print("\nTasks are now organized by priority and deadline:")

        for idx, task in enumerate(self.tasks, start=1):
            print(
                f"{idx}. {task['title']} - "
                f"Course: {task.get('course', 'Uncategorized')} - "
                f"Priority: {task['priority']} - "
                f"Deadline: {task['deadline']}"
            )

    def search_tasks(self, keyword):
        keyword = keyword.strip().lower()

        matches = [
            task for task in self.tasks
            if keyword in task['title'].lower()
            or keyword in task['description'].lower()
            or keyword in task.get('course', 'Uncategorized').lower()
        ]

        if matches:
            print(f"\nTasks containing '{keyword}':")

            for task in matches:
                print(
                    f"{task['title']} - "
                    f"Course: {task.get('course', 'Uncategorized')} "
                    f"- Deadline: {task['deadline']} "
                    f"- Priority: {task['priority']} "
                    f"- Description: {task['description']}"
                )
        else:
            print(f"No tasks found containing '{keyword}'.")


if __name__ == "__main__":
    planner = StudentPlanner()

    while True:
        print("\nStudent Planner Menu:")
        print("1. Add Task")
        print("2. List Tasks")
        print("3. Remove Task")
        print("4. Upcoming Tasks")
        print("5. Overdue Tasks")
        print("6. Edit Task")
        print("7. Prioritize Tasks")
        print("8. Search Tasks")
        print("9. Save and Exit")
        print("10. Exit without Saving")

        choice = input("Enter your choice (1-10): ")

        if choice == '1':
            title = input("Enter task title: ")

            if not title.strip():
                print("Error: Task title cannot be empty.")
                continue

            deadline = input(
                "Enter task deadline (format: YYYY-MM-DD HH:MM): "
            )

            try:
                datetime.strptime(deadline, '%Y-%m-%d %H:%M')
            except ValueError:
                print("Error: Please enter the deadline in YYYY-MM-DD HH:MM format.")
                continue

            description = input("Enter task description (optional): ")
            priority = input(
                "Enter task priority (Low/Medium/High, default is Low): "
            ).capitalize()

            priority = (
                priority if priority in ['Low', 'Medium', 'High'] else 'Low'
            )

            course = input(
                "Enter course name (example: BLAW, Python, English): "
            )

            planner.add_task(
                title, deadline, description, priority, course
            )

        elif choice == '2':
            planner.list_tasks()

        elif choice == '3':
            try:
                index = int(input("Enter the index of the task to remove: "))
                planner.remove_task(index)
            except ValueError:
                print("Please enter a valid number.")

        elif choice == '4':
            try:
                days = int(input("Enter the number of days to look ahead: "))
                planner.upcoming_tasks(days)
            except ValueError:
                print("Please enter a valid number of days.")

        elif choice == '5':
            planner.overdue_tasks()

        elif choice == '6':
            try:
                index = int(input("Enter the index of the task to edit: "))

                if not 1 <= index <= len(planner.tasks):
                    print("Invalid task index.")
                    continue

                title = input(
                    "Enter new task title (press Enter to keep the current title): "
                )
                deadline = input(
                    "Enter new task deadline (press Enter to keep the current deadline): "
                )
                description = input(
                    "Enter new task description (press Enter to keep the current description): "
                )
                priority = input(
                    "Enter new task priority (Low/Medium/High, press Enter to keep the current priority): "
                ).capitalize()

                priority = (
                    priority if priority in ['Low', 'Medium', 'High'] else None
                )

                course = input(
                    "Enter new course name (press Enter to keep the current course): "
                )

                planner.edit_task(
                    index, title, deadline, description, priority, course
                )

            except ValueError:
                print("Please enter a valid task number.")

        elif choice == '7':
            planner.prioritize_tasks()

        elif choice == '8':
            keyword = input(
                "Enter a keyword to search by title, description, or course: "
            )
            planner.search_tasks(keyword)

        elif choice == '9':
            planner.save_data()
            print("Data saved. Exiting Student Planner.")
            break

        elif choice == '10':
            print("Exiting Student Planner without saving.")
            break

        else:
            print("Invalid choice. Please enter a number between 1 and 10.")
