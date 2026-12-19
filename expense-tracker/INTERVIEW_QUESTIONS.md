# Interview Questions for This Project

Try answering each one out loud *before* asking for the answer.

## Basics
1. What is a REST API? What do GET, POST, PATCH and DELETE mean?
2. Why PATCH for update and not PUT?
3. Why does create return 201 and delete return 204?
4. What do 400, 404, 409 and 422 mean, and where does each appear in your project?
5. What is FastAPI? Why is it called "fast"?

## Pydantic and validation
6. What is the difference between a Pydantic schema and a SQLAlchemy model? Why keep both?
7. Where does validation happen in your project? What happens on invalid input?
8. What does `from_attributes=True` do?
9. What does `model_dump(exclude_unset=True)` do and why is it needed for PATCH?
10. How do you stop a client from sending a negative amount or 3 decimal places?

## Database and SQLAlchemy
11. What are an engine and a session? Why one session per request?
12. Why `Numeric` instead of `Float` for money?
13. What is a foreign key? What is a one-to-many relationship (your category → expenses)?
14. Why is `expense_date` indexed? What is the cost of an index?
15. What does `db.refresh()` do after `commit()`?
16. How does your monthly summary query work? Explain GROUP BY and SUM.
17. What happens if you delete a category that still has expenses? How would you handle it?

## FastAPI internals
18. What is dependency injection? How does `Depends(get_db)` work?
19. Why does `get_db` use `yield` and `finally`?
20. Why must `/expenses/summary` be declared before `/expenses/{expense_id}`?
21. What does `response_model` do?

## Testing
22. How do your tests avoid touching the real PostgreSQL database?
23. What is a pytest fixture? Which ones did you write?
24. What is `dependency_overrides`?
25. What edge cases did you test? Which ones are still missing?

## Design and scenarios
26. Why a separate `crud.py` instead of putting queries in the endpoints?
27. What happens if two requests update the same expense at the same time?
28. How would you add user login with JWT so each user sees only their expenses?
29. 10 million expenses and the summary is slow. What do you do?
30. How would you deploy this (Docker, environment variables, migrations)?
