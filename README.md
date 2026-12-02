# CampusFlow

CampusFlow is a campus support and ticket management system for reporting, tracking and resolving everyday university issues.

Students and campus users can submit support requests, while support teams can organise tickets, assign responsibility, monitor progress and review outstanding work. The system is intended to make campus support easier to follow and manage.

## Main areas

- Submit and track support tickets.
- Review ticket status and priority.
- Organise requests by category and department.
- Monitor workload and resolution activity.
- View reports on support requests.
- Use ticket classification and troubleshooting assistance where configured.

## Run locally

```bash
pip install -r requirements.txt
streamlit run app.py
```

Use the entry point and setup instructions in the project if your local version uses a different application command.

## Project

CampusFlow is built with Python and Streamlit. Ticket records are stored by the application; configure suitable persistent storage before using it for an operational campus service.