# Help Desk Ticketing

A help desk ticketing API built with FastAPI. Customers report problems, and agents take tickets and move them through to a close.

**Status:** in development. This README describes the version one design.

## Data model

### Users

Customers and agents share one table.

| Field     | Type | Required | Notes                 |
| --------- | ---- | -------- | --------------------- |
| `user_id` | int  | Yes      | Set by the system     |
| `email`   | str  | Yes      | Must be unique        |
| `role`    | enum | Yes      | `customer` or `agent` |

### Tickets

| Field         | Type     | Required | Notes                         |
| ------------- | -------- | -------- | ----------------------------- |
| `ticket_id`   | int      | Yes      | Set by the system             |
| `ticket_name` | str      | Yes      | Short title                   |
| `description` | str      | No       |                               |
| `status`      | enum     | Yes      | Starts as Open                |
| `priority`    | enum     | Yes      | Low, Medium, High or Critical |
| `customer_id` | int      | Yes      | The user who reported it      |
| `assigned_to` | int      | No       | The agent working on it       |
| `date_opened` | datetime | Yes      | Set by the system             |
| `date_closed` | datetime | No       | Set by the system             |

## Status flow

| From                | Can move to                 |
| ------------------- | --------------------------- |
| Open                | In Progress, Closed         |
| In Progress         | Waiting on Customer, Closed |
| Waiting on Customer | In Progress, Closed         |
| Closed              | In Progress (reopened)      |

## Rules

1. Only the status moves above are allowed. Anything else returns `409`.
2. `assigned_to` can only be empty while a ticket is Open, so a ticket needs an agent before it can be closed.
3. Only users with the `agent` role can be assigned.
4. `date_closed` has a value only while a ticket is Closed. It is cleared when a ticket is reopened.
5. `ticket_id`, `date_opened` and `date_closed` cannot be edited through the API.
6. Updates are checked against the ticket as it would look after the change.
7. New tickets start with Medium priority, which an agent can change.
8. If any part of an update is invalid, the whole update is rejected.
9. Sending the status a ticket already has does nothing and is not an error.
10. New tickets are created with a `customer_email`, and the ticket stores that user's `customer_id`. The email is matched to a user ignoring upper and lower case.
11. If no user has that email, a new user with the `customer` role is created. The new user and the ticket are saved together, so if one fails, neither is saved.
12. A `customer_email` that is not a valid email returns `422`.
13. Agents can report tickets too, so `customer_email` can belong to an agent.
14. `ticket_name` cannot be empty or only spaces. This returns `422`.

## Endpoints

| Method | Path                   | Purpose                                       |
| ------ | ---------------------- | --------------------------------------------- |
| POST   | `/tickets`             | Create a ticket                               |
| GET    | `/tickets`             | List all tickets                              |
| GET    | `/tickets/{ticket_id}` | Get one ticket                                |
| PATCH  | `/tickets/{ticket_id}` | Edit, assign or change the status of a ticket |

## Tech

- Python and FastAPI
- SQLite for version one, with a planned move to PostgreSQL
- Test users are loaded with a script

## Known limitations

- Reopening a ticket clears its first close time, so time to close covers the whole period since it was opened.
- There is no login yet.
- Tickets cannot be deleted.

## Planned for version two

- Assign tickets automatically to the agent who has been free the longest
- Suggest a priority from the title and description
- Keep an audit history of ticket changes
- Delete closed tickets that haven't been reopened after a set period
- Add login and permissions
