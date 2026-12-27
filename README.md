# web-development# Login with Supabase Auth (Streamlit)

## 1. Install
    pip install -r requirements.txt

## 2. Configure secrets
Copy `.streamlit/secrets.toml.example` to `.streamlit/secrets.toml` and fill in:

- `SUPABASE_URL`: your project URL (shown in the dashboard's Connect dialog).
- `SUPABASE_KEY`: the publishable key (`sb_publishable_...`) or legacy anon key,
  under Project Settings > API Keys. Never use a secret or service_role key.

On Streamlit Community Cloud, paste the same two lines into the app's Secrets settings.
Never commit `secrets.toml`.

## 3. Lock down Supabase
Authentication > Sign In / Providers:
- keep the Email provider enabled;
- turn **Allow new users to sign up** off, and save.

## 4. Create the first admin
1. Authentication > Users > Add user > Create new user.
2. Enter the email and a strong password, and tick **Auto Confirm User**.
3. In the SQL Editor, assign the role (replace the email):

       update auth.users
       set raw_app_meta_data =
           coalesce(raw_app_meta_data, '{}'::jsonb) || '{"role": "admin"}'::jsonb
       where email = 'you@example.com';

4. Check it:

       select email, raw_app_meta_data, email_confirmed_at
       from auth.users where email = 'you@example.com';

For a teacher, use `"teacher"`. The role is stored in `app_metadata`, which users
cannot change themselves. Log out and in again after changing a role.

## 5. Run
    streamlit run app.py

## 6. Protect your data too
Page checks protect the screens only. Enable Row Level Security on every table, e.g.

    alter table public.students enable row level security;
    create policy "staff can read students" on public.students for select to authenticated
    using ((select auth.jwt() -> 'app_metadata' ->> 'role') in ('admin', 'teacher'));

Query through `auth.get_client()` so requests carry the logged-in user's token.

## Adding a page
Create it in `views/`, call `require_role(...)` first, and add it to `pages` in `app.py`.

## If a correct password is still refused
- The account must be in Authentication > Users. A row in your own table is not a login.
- The URL and key must come from the same project that holds the user.
- Reset that user's password; check for a trailing space picked up when copying it.

## Limits
- Login survives page reruns, but a browser refresh or new tab starts a new
  Streamlit session and asks for login again.
- A removed role takes effect when the access token is next refreshed, or at next login.

## Tests
    python tests/test_login.py

These use a local stand-in for Supabase Auth, not your project.
