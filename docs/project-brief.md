# Full-Stack Group Project Brief

## AI Developer and AI Engineering Programme

### Project Overview

Each group will design and build one functional full-stack web application from the project options below.

The purpose of this project is to practise the concepts covered so far in the programme:

- HTML, CSS, and JavaScript.
- Python and FastAPI.
- MySQL and SQLAlchemy.
- Pydantic data validation.
- REST API development and CRUD operations.
- User registration and login.
- Password hashing and password verification.
- Connecting a frontend to a backend using JavaScript `fetch()`.
- Git and GitHub collaboration.

**Important:** The project must stay within the topics already taught. JWT authentication, protected routes, and role-based access control are not requirements because they have not yet been covered.

---
## Project 3: Customer Support Ticketing System

### Project Overview

Build a web application where users can submit complaints, enquiries, or support requests.

The application should allow users to view submitted tickets, add messages, and monitor the status of their requests.

### Main Features

1. User registration and login.
2. Submit a support ticket with a subject and description.
3. View submitted tickets.
4. View the details of a ticket.
5. Add messages or follow-up comments to a ticket.
6. Update a ticket's status (Open, In Progress, or Resolved).
7. View ticket history.
8. Search or filter tickets by status.

### Suggested Database Tables (Starting Point)

- `users`
- `tickets`
- `ticket_categories`
- `ticket_messages`

---

# Part 2: Common Technical Requirements

Every group must use the following technologies:

| Component | Technology |
|---|---|
| Frontend structure | HTML |
| Frontend styling | CSS |
| Frontend functionality | JavaScript |
| Backend | Python and FastAPI |
| Database | MySQL |
| ORM | SQLAlchemy |
| Data validation | Pydantic |
| Password hashing | Bcrypt |
| API testing | Postman and FastAPI Swagger UI |
| Version control | Git and GitHub |

## 2.1 Frontend Requirements

The frontend should:

1. Have a clear and easy-to-use interface.
2. Include the pages needed for the selected project.
3. Provide forms for creating and updating records.
4. Use JavaScript to handle user interactions.
5. Send requests to the FastAPI backend using `fetch()`.
6. Display information retrieved from the backend.
7. Show appropriate success and error messages.
8. Work on common desktop and mobile screen sizes.

## 2.2 Backend Requirements

The backend should:

1. Be developed using FastAPI.
2. Provide API endpoints for the main application features.
3. Use appropriate HTTP methods: `GET`, `POST`, `PUT` or `PATCH`, and `DELETE`.
4. Use Pydantic schemas to validate request data.
5. Use SQLAlchemy to interact with the MySQL database.
6. Return appropriate responses and HTTP status codes.
7. Be organised into clear files and modules.
8. Provide API documentation through FastAPI Swagger UI.

## 2.3 Database Requirements

The database should:

1. Be implemented using MySQL.
2. Have suitable tables for the selected project.
3. Use primary keys and foreign keys where appropriate.
4. Represent relationships between tables correctly.
5. Store application data persistently.
6. Avoid unnecessary duplication of data.

## 2.4 User Registration and Login Requirements

Each project should include basic user registration and login functionality.

Students should demonstrate that they can:

1. Register a new user.
2. Validate registration data using Pydantic.
3. Check whether an email address is already registered.
4. Hash passwords before saving them.
5. Store user information in MySQL.
6. Verify a submitted password during login.
7. Return appropriate responses for successful and unsuccessful login attempts.

**Scope Note:** For this project, implement only the registration and login concepts already taught. Do not add JWT authentication, protected routes, or role-based access control at this stage.

---

# Part 3: Team Collaboration

Each group should:

1. Create a GitHub repository for the project.
2. Share the work among group members.
3. Use Git to track changes.
4. Make regular and meaningful commits.
5. Keep the project files organised.
6. Ensure every member contributes to the project.
7. Ensure every member understands how the frontend, backend, and database work together.

---

# Part 4: Project Deliverables

Each group must submit:

1. **GitHub Repository:** A repository containing the complete source code.
2. **Frontend:** A working interface built with HTML, CSS, and JavaScript.
3. **Backend:** A FastAPI application with the required endpoints.
4. **Database:** A MySQL database connected through SQLAlchemy.
5. **Registration and Login:** Working user registration and login functionality.
6. **API Documentation:** The FastAPI Swagger UI documentation.
7. **README.md:** A short explanation of the project, its features, technologies, and setup instructions.
8. **Demonstration:** A demonstration video of the working application.

**Important:** Do not upload passwords, API keys, database credentials, or secret values to GitHub. Use environment variables for sensitive configuration.

---

# Part 5: Suggested Development Stages (Starting Point)

## Stage 1: Planning

- Understand the selected project.
- Identify the main features.
- Sketch the frontend pages.
- Plan the database tables and relationships.
- Create the GitHub repository.

**Expected Output:** Project plan, database design, basic wireframes, and GitHub repository.

## Stage 2: Backend and Database Development

- Set up the FastAPI application.
- Connect FastAPI to MySQL.
- Create SQLAlchemy models.
- Create Pydantic schemas.
- Implement the required CRUD endpoints.
- Implement user registration and login.
- Test endpoints using Swagger UI or Postman.

**Expected Output:** A working backend connected to a persistent MySQL database.

## Stage 3: Frontend Development

- Build the pages using HTML and CSS.
- Add functionality using JavaScript.
- Create forms for the main application features.
- Connect the frontend to the backend using `fetch()`.
- Display data returned by the API.

**Expected Output:** A functional frontend that communicates with the backend.

## Stage 4: Integration and Testing

- Test the frontend and backend together.
- Test registration and login.
- Test the CRUD operations.
- Check that data is saved and retrieved from MySQL.
- Fix errors and improve the user experience.

**Expected Output:** A working, integrated full-stack application.

## Stage 5: Final Demonstration

Each group should demonstrate the application and briefly explain:

- The problem the project solves.
- The main features.
- The frontend structure.
- The FastAPI endpoints.
- The database tables and relationships.
- How the frontend communicates with the backend.
- Each group member's contribution.

---

# Part 6: Assessment Criteria

| Assessment Area | Marks |
|---|---:|
| Frontend design and functionality | 20 |
| Backend API development | 20 |
| Database design and integration | 20 |
| User registration and login | 15 |
| Frontend-backend integration | 15 |
| GitHub collaboration and code organisation | 5 |
| Project demonstration | 5 |
| **Total** | **100** |

### Assessment Expectations

- A visually attractive frontend without working backend integration will not receive full marks.
- A backend that works only through Swagger UI, without a connected frontend, will not receive full marks.
- Application data must be saved and retrieved from MySQL.
- Registration and login must work correctly.
- The group should be able to explain its code and demonstrate the main features.
- Individual contributions may be considered during the assessment.

---

# Part 7: Important Guidelines

1. Build the core application before attempting additional features.
2. Do not use hardcoded data as a substitute for database integration.
3. Do not copy an entire project from another group or an online repository.
4. Use meaningful variable names and organise your code properly.
5. Test each feature before integrating it with the rest of the application.
6. Keep your GitHub repository updated throughout development.
7. Every group member should understand the overall project, not just their assigned section.
8. Do not introduce technologies or concepts that have not yet been covered in the programme.

---

# Final Goal

By the end of this project, each group should have developed and demonstrated a functional full-stack application that solves a practical problem.

The project should demonstrate that students can bring together frontend development, backend development, database management, API integration, user registration and login, and teamwork to build a working software application.