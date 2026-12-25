
# Smart Roster Management System

A browser-based tool that helps an operations manager plan, check and adjust a monthly roster across brands, processes and pods.

**Live app:** **Live app:** [Smart Roster Management System]( https://j-smart-roster-management-system.streamlit.app) (password is shared in the submission email)

**Stack:** Python, Streamlit, Supabase (PostgreSQL)

## What it does

- Generates a monthly roster from operating days, holidays, leaves, weekly offs and staffing rules.
- Shows coverage gaps with the reason, and suggests free (untrained) people.
- Company, pod, brand, process and employee views.
- Add or cancel leave and comp-off, and see the impact.
- Manual roster edits with validation.
- Manage employees, assignments, processes, holidays, new brands and pod leads.

## How to use:

Enter the password in the sidebar, choose the year and month (the sample data is for January 2027), then click **Generate Roster**. All pages use that roster. Click it again if you change the year or month, or refresh the browser.

## Approach

The scheduling logic (`scheduler.py`) is kept separate from the screens. It is a rule-based (greedy) scheduler: easy to explain and predictable, though not guaranteed to find the best possible roster.

| **File** | **Purpose** |
|---|---|
| `app.py` | Password, navigation, monthly grid |
| `scheduler.py` | Roster generation and gap detection |
| `views.py` | The five views |
| `changes.py` | Leave and its impact |
| `edit.py` | Manual edits and validation |
| `manage.py` | Data management |

## Setup

1. Create a Supabase project and run `schema.sql`, then `seed.sql`, in the SQL Editor.
2. `python -m venv venv`, activate it, then `pip install -r requirements.txt`.
3. Copy `secrets.toml.example` to `.streamlit/secrets.toml` and fill in the values.
4. Run the application:

   ```bash
   streamlit run app.py
   ```

## Sample data and assumptions

- 32 employees, 4 pods, 25 fictional brands. 20 brands (80%) have one main person for all processes; 5 are shared by 2-3 people.
- Some brands have no backup, to demonstrate coverage gaps.
- Each employee has one fixed weekly off and a limit of brands per day.
- Shift timings are not modelled.
- Public holidays are a small sample list and can be edited in the app.

## How I think

**1. How did you model the relationships?**

I kept it simple. Every employee is in a pod, and every pod has a lead. Each brand has processes like CS or NDR, with their own working days and staff needed. A separate assignments table says who does what, as main or backup.

**2. How does the roster get generated and checked?**

It goes day by day. First it checks which jobs run, then applies any manual changes, then puts the main people on. If a job is still short, it tries backups, and as a last option asks a trained person to work on their weekly off. If that's still not enough, it shows a gap with the reason.

**3. Single-person vs shared brands?**

Both work the same way in the data. The difference is that if a brand has only one person, everything stops when they're away, so it needs a backup.

**4. What if that one person is unavailable?**

The app tries a backup first. If nobody trained can cover, it flags the gap and suggests free people who would need training.

**5. What about conflicts or not enough staff?**

Leave is never overridden, and neither is the daily brand limit. A weekly off can give way if a client needs coverage, and that person gets a comp-off. I'd rather show a gap than fake a full roster.

**6. What's automated and what's manual?**

The app builds the roster, uses backups and flags problems. The manager decides leave, backups, comp-off dates and one-off changes, because those depend on people and context.

**7. If the team doubled?**

I'd save published rosters instead of rebuilding them each time, make data loading faster, add CSV upload and separate logins, and look at a proper optimisation library.

**8. With one more week?**

I'd make preferred offs count while generating, schedule comp-offs, add an approval step, share weekly offs more fairly and write tests.

## Limitations

- Preferred weekly off does not influence generation.
- Rosters are recalculated, not saved or published.
- Comp-off dates are chosen by the manager.
- No shift timings, one shared password, and pods or brands cannot be deleted from the app.

## Use of AI

I used Claude as an AI assistant throughout the development process, and it generated most of the code based on the requirements and changes I described. I set up the Supabase database and project, tested the features, identified issues, and guided the necessary changes to make the application work as expected. I also worked on the pod lead editing and password check features and handled the deployment.
