"""
ESPN NBA Fantasy Transaction Analyser

This script authenticates with the ESPN Fantasy API and counts the number of transactions
(Adds, Drops, Trades) for each team in a league.

Dependencies:
    python3 -m pip install espn-api pandas

Usage:
    python3 espn_transaction_analyser.py --league_id <LEAGUE_ID> --year <YEAR> --espn_s2 <ESPN_S2_COOKIE> --swid <SWID_COOKIE>

"""
import argparse
import pandas as pd
from espn_api.basketball import League
from typing import List, Dict, Any

def authenticate_and_get_league(league_id: int, year: int, espn_s2: str, swid: str) -> League:
    """
    Authenticates with the ESPN Fantasy API and returns a League object.
    
    Args:
        league_id: The unique ID of the ESPN league.
        year: The season year (e.g., 2024).
        espn_s2: The 'espn_s2' cookie value.
        swid: The 'SWID' cookie value.
        
    Returns:
        A League object from espn_api.basketball.
    """
    print(f"Authenticating for League ID {league_id}, Year {year}...")
    try:
        league = League(league_id=league_id, year=year, espn_s2=espn_s2, swid=swid)
        return league
    except Exception as e:
        raise ConnectionError(f"Failed to authenticate or fetch league data: {e}")

def get_transaction_data(league: League) -> List[Dict[str, Any]]:
    """
    Retrieves recent activity/transactions from the league.
    
    Args:
        league: The authenticated League object.
        
    Returns:
        A list of transaction dictionaries suitable for DataFrame conversion.
    """
    print("Fetching recent activity...")
    # recent_activity() returns a list of Activity objects
    # We need to process these objects to find team identifiers and actions.
    try:
        activity = league.recent_activity(size=1000) # Fetch more activity
        print(f"DEBUG: Fetched {len(activity)} activity items.")
    except Exception as e:
        print(f"Warning: Could not fetch recent activity: {e}")
        return []

    transactions_list = []
    
    # Use 'date' as a proxy for a unique Transaction ID per activity
    # (assuming actions within the same activity share the same date/timestamp)
    # We will store this to allow counting "Events" vs "Operations".
    
    if activity:
        print(f"DEBUG: First activity item type: {type(activity[0])}")
        print(f"DEBUG: First activity item attributes: {dir(activity[0])}")
        try:
             print(f"DEBUG: First activity item actions: {activity[0].actions}")
        except:
             pass

    for action in activity:
        # Each action is an Activity object.
        
        # Unique ID for this transaction event:
        # We can use the timestamp 'date'.
        event_id = action.date if hasattr(action, 'date') else None
        
        if not hasattr(action, 'actions'):
            continue
            
        for sub_action in action.actions:
            # sub_action is typically a list/tuple: (TeamObject, ActionTypeString, PlayerNameString or Object)
            
            # Robust extraction
            team_name = None
            player_name = None
            action_type = "Transaction"
            
            if len(sub_action) >= 1:
                # 0: Team
                if hasattr(sub_action[0], 'team_name'):
                    team_name = sub_action[0].team_name
                elif isinstance(sub_action[0], str):
                     team_name = sub_action[0]
            
            if len(sub_action) >= 3:
                # 2: Player
                if hasattr(sub_action[2], 'name'):
                    player_name = sub_action[2].name
                elif isinstance(sub_action[2], str):
                    player_name = sub_action[2]
            
            if team_name and player_name:
                 transactions_list.append({
                     "Team Name": team_name,
                     "Player Name": player_name,
                     "Action Type": action_type,
                     "Event ID": event_id
                 })

    return transactions_list

def aggregate_transactions(transactions_list: List[Dict[str, Any]], all_teams: List[str]) -> (pd.DataFrame, pd.DataFrame):
    """
    Aggregates transaction counts.
    
    Team counts: Based on unique transaction events (Event ID) per team.
    Player counts: Based on total involvement counts.
    """
    print("Aggregating transaction data...")
    
    if not transactions_list:
        team_df = pd.DataFrame({'Team Name': all_teams, 'Total Transactions': 0}).sort_values(by='Team Name')
        player_df = pd.DataFrame(columns=['Player Name', 'Total Transactions'])
        return team_df, player_df
        
    df = pd.DataFrame(transactions_list)
    
    # 1. Team Counts (Unique Events)
    # Group by Team and Count Unique 'Event ID'
    team_counts = df.groupby('Team Name')['Event ID'].nunique().reset_index()
    team_counts.columns = ['Team Name', 'Total Transactions']
    
    # Ensure all teams
    existing_teams = set(team_counts['Team Name'])
    missing_teams = [t for t in all_teams if t not in existing_teams]
    
    if missing_teams:
        missing_df = pd.DataFrame({'Team Name': missing_teams, 'Total Transactions': 0})
        team_counts = pd.concat([team_counts, missing_df], ignore_index=True)
    
    team_counts = team_counts.sort_values(by='Total Transactions', ascending=False).reset_index(drop=True)

    # 2. Player Counts (Total Involvement)
    player_counts = df['Player Name'].value_counts().reset_index()
    player_counts.columns = ['Player Name', 'Total Transactions']
    player_counts = player_counts.sort_values(by='Total Transactions', ascending=False).reset_index(drop=True)

    return team_counts, player_counts

def main():
    parser = argparse.ArgumentParser(description="Analyze ESPN NBA Fantasy Transactions.")
    parser.add_argument("--league_id", type=int, required=True, help="ESPN League ID")
    parser.add_argument("--year", type=int, required=True, help="Season Year (e.g., 2024)")
    parser.add_argument("--espn_s2", type=str, required=True, help="espn_s2 cookie")
    parser.add_argument("--swid", type=str, required=True, help="swid cookie")
    
    args = parser.parse_args()
    
    # 1. Authenticate
    try:
        league = authenticate_and_get_league(args.league_id, args.year, args.espn_s2, args.swid)
        print(f"Successfully connected to league: {league.settings.name if hasattr(league, 'settings') else args.league_id}")
    except Exception as e:
        print(f"Error: {e}")
        return

    # Get list of all teams for completeness
    all_teams = [t.team_name for t in league.teams]

    # 2. Get Data
    transactions = get_transaction_data(league)
    print(f"Found {len(transactions)} transaction events from recent activity.")

    # 3. Aggregate
    team_df, player_df = aggregate_transactions(transactions, all_teams)

    # 4. Output
    print("\nTransaction Counts per Team:")
    print(team_df.to_string(index=False))
    
    print("\nMost Transacted Players:")
    if not player_df.empty:
        print(player_df.head(20).to_string(index=False))
    else:
        print("No player transactions found.")

if __name__ == "__main__":
    main()
