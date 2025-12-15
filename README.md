# ESPN NBA Fantasy Transaction Analyser

This is a **for fun project** designed to analyze transaction activity in ESPN NBA Fantasy leagues.

It connects to your league and aggregates data to show:
*   Which teams are the most active (counting unique adds/drops/trades).
*   Which players are the most frequently transacted.

It provides a simple way to see who is trying the hardest (or panicking the most) in your fantasy league!

## Inputs
To run the analysis, you will need the following information from your league:
*   **League ID**: Your unique ESPN league ID.
*   **Season Year**: The current receiving year (e.g., 2024).
*   **espn_s2 Cookie**: Your private authentication cookie.
*   **swid Cookie**: Your private SWID authentication cookie.

## Output
The script prints two tables to your terminal:
1.  **Transaction Counts per Team**: A leaderboard of total transaction events by team.
2.  **Most Transacted Players**: A list of players sorted by how many times they have been added/dropped/traded.
