import re
from filters import apply_filters

class PitchingQueries:

    def query_pitching_stats(df, people, query):
        query = query.lower().strip()

        column_map = {
                'strikeout': 'SO', 'strikeouts': 'SO', 'so': 'SO', 'k': 'SO', 'ks': 'SO',
                'win': 'W', 'wins': 'W',
                'loss': 'L', 'losses': 'L',
                'era': 'ERA',
                'whip': 'WHIP',
                'k/9': 'K9', 'k9': 'K9',
                'bb/9': 'BB9', 'bb9': 'BB9',
                'k/bb': 'K/BB', 'kbb': 'K/BB',
                'walk': 'BB', 'walks': 'BB',
                'game': 'G', 'games': 'G',
                'save': 'SV', 'saves': 'SV',
                'hit': 'H', 'hits': 'H',
                'home run': 'HR', 'home runs': 'HR', 'hr': 'HR',
                'inning': 'IPouts', 'innings': 'IPouts', 'ip': 'IPouts',
                'games started': 'GS', 'starts': 'GS',
                'complete game': 'CG', 'complete games': 'CG',
                'shutout': 'SHO', 'shutouts': 'SHO',
                'year': 'yearID',
                'player': 'playerID',
                'team': 'teamID'
        }

        stat_column = None
        for term, col in sorted(column_map.items(), key=lambda x: len(x[0]), reverse=True):
            if term in query:
                stat_column = col
                break

        if not stat_column:
            return "Sorry I couldn't identify which stat you're asking about. Try: strikouts, wins, ERA, saves, etc"

        n = 10
        ascending = False
        show_all = False

        if any(phrase in query for phrase in ['all results', 'everyone', 'all players', 'all pitchers', 'all', 'show all']):
            show_all = True

        pre_group_filters = []
        post_group_filters = []

        is_combined = any(word in query for word in ['combined', 'total', 'career', 'cumulative', 'sum'])
        group_by_player = False

        era_under_1 = re.search(r'era\s+(?:under|below|less than)\s+(\d+\.?\d*)', query)
        era_under_2 = re.search(r'(?:under|below|less than)\s+(\d+\.?\d*)\s+era', query)

        if era_under_1:
            post_group_filters.append(('ERA', '<', float(era_under_1.group(1))))
        elif era_under_2:
            post_group_filters.append(('ERA', '<', float(era_under_2.group(1))))

        era_over_1 = re.search(r'era\s+(?:over|above|greater than|higher than|more than)\s+(\d+\.?\d*)', query)
        era_over_2 = re.search(r'(?:over|above|greater than|higher than|more than)\s+(\d+\.?\d*)\s+era', query)

        if era_over_1:
            post_group_filters.append(('ERA', '>', float(era_over_1.group(1))))
        elif era_over_2:
            post_group_filters.append(('ERA', '>', float(era_over_2.group(1))))

        single_season = any(
            phrase in query
            for phrase in ['single season', 'individual season', 'one season']
        )

        since_match = re.search(r'\bsince\s+((?:19|20)\d{2})\b', query)

        year_range_match = re.search(
            r'\b((?:19|20)\d{2})\s*(?:to|-|through)\s*((?:19|20)\d{2})\b',
            query
        )

        if since_match:
            year = int(since_match.group(1))
            pre_group_filters.append(('yearID', '>=', year))
            group_by_player = not single_season
            

        elif year_range_match:
            year_start = int(year_range_match.group(1))
            year_end = int(year_range_match.group(2))

            pre_group_filters.append(('yearID', '>=', year_start))
            pre_group_filters.append(('yearID', '<=', year_end))

            group_by_player = not single_season

        else:
            year_match = re.search(r'\b((?:19|20)\d{2})\b', query)
            if year_match:
                year = int(year_match.group(1))
                pre_group_filters.append(('yearID', '==', year))

                group_by_player = False

        if 'modern era' in query or 'modern' in query:
            pre_group_filters.append(('yearID', '>=', 1920))

        ip_match = re.search(
            r'(?:minimum|min|at least|over|more than)\s+(\d+)\s*(?:ip|innings|innings pitched)',
            query
        )

        if ip_match:
            innings = int(ip_match.group(1))
            post_group_filters.append(('IPouts', '>=', innings * 3))

        under_ip_match = re.search(
            r'(?:under|below|less than|fewer than)\s+(\d+)\s*(?:ip|innings|innings pitched)',
            query
        )

        if under_ip_match:
            innings = int(under_ip_match.group(1))
            post_group_filters.append(('IPouts', '<', innings * 3))

        starts_match = re.search(
            r'(?:minimum|min|at least|over|more than)\s+(\d+)\s*(?:starts|games started|gs)',
            query
        )
        if starts_match:
            post_group_filters.append(('GS', '>=', int(starts_match.group(1))))

        games_match = re.search(
            r'(?:minimum|min|at least|over|more than)\s+(\d+)\s*(?:games|appearances)',
            query
        )
        if games_match:
            post_group_filters.append(('G', '>=', int(games_match.group(1))))

        if 'qualified' in query:
            post_group_filters.append(('IPouts', '>=', 486))  # 162 innings

        if any(phrase in query for phrase in ['sp', 'starting pitcher', 'starter', 'starters']):
            post_group_filters.append(("GS%", ">=", 0.70))

        general_stat_filter = re.search(r'(?:minimum|min|at least|over|more than)\s+(\d+)\s+([\w\s]+)', query)

        if general_stat_filter:
            value = int(general_stat_filter.group(1))
            stat_phrase = general_stat_filter.group(2).strip()
            ascending = False

            for term, col in sorted(column_map.items(), key=lambda x: len(x[0]), reverse=True):
                if term in stat_phrase:
                    post_group_filters.append((col, '>=', value))
                    break

        if 'least' in query or 'fewest' in query or 'worst' in query or 'lowest' in query:
            ascending = True

        limit_match = re.search(r'\b(top|bottom|first|last)\s+(\d+)\b', query)
        if limit_match:
            n = int(limit_match.group(2))
            if limit_match.group(1) in ['bottom', 'last']:
                ascending = True

        # Lower is normally better for these pitching stats
        if stat_column in ['ERA', 'WHIP', 'BB9']:
            ascending = True

        # But allow explicit "highest/worst" queries to reverse it
        if stat_column in ['ERA', 'WHIP', 'BB9'] and any(
            word in query for word in ['highest', 'most', 'worst']
        ):
            ascending = False

        try:
            result_df = df.copy()
            result_df = result_df.reset_index(drop=True)
            result_df.index = result_df.index + 1

            result_df = apply_filters(result_df, pre_group_filters)

            result_df['IP'] = (result_df['IPouts'] / 3).round(1)

            result_df['ERA'] = ((result_df['ER'] * 27) / result_df['IPouts']).round(2)

            result_df['WHIP'] = (
                (result_df['BB'] + result_df['H']) / (result_df['IPouts'] / 3)
            ).round(2)

            result_df['K9'] = ((result_df['SO'] * 27) / result_df['IPouts']).round(2)
            result_df['BB9'] = ((result_df['BB'] * 27) / result_df['IPouts']).round(2)

            result_df['K/BB'] = (result_df['SO'] / result_df['BB']).round(2)

            if group_by_player:
                sum_cols = [
                    'W', 'L', 'G', 'GS', 'CG', 'SHO', 'SV',
                    'IPouts', 'H', 'ER', 'HR', 'BB', 'SO',
                    'IBB', 'WP', 'HBP', 'BK', 'BFP', 'GF',
                    'R', 'SH', 'SF', 'GIDP'
                ]

                sum_cols = [col for col in sum_cols if col in result_df.columns]

                result_df = result_df.groupby('playerID')[sum_cols].sum().reset_index()

            result_df['IP'] = (result_df['IPouts'] / 3).round(1)

            result_df['ERA'] = ((result_df['ER'] * 27) / result_df['IPouts']).round(2)

            result_df['WHIP'] = (
                (result_df['BB'] + result_df['H']) / (result_df['IPouts'] / 3)
            ).round(2)

            result_df['K9'] = ((result_df['SO'] * 27) / result_df['IPouts']).round(2)

            result_df['BB9'] = ((result_df['BB'] * 27) / result_df['IPouts']).round(2)

            result_df['K/BB'] = (result_df['SO'] / result_df['BB']).round(2)

            result_df['GS%'] = (result_df['GS'] / result_df['G']).round(3)

            result_df = apply_filters(result_df, post_group_filters)

            if stat_column not in result_df.columns:
                return f"Error: Column '{stat_column}' not found in the data."

            result_df = result_df.sort_values(stat_column, ascending=ascending)

            if not show_all:
                result_df = result_df.head(n)

            display_cols = ['playerID']

            if not group_by_player:
                display_cols.append('yearID')

            display_cols.append(stat_column)

            for col in ['W', 'L', 'G', 'GS', 'GS%', 'IP', 'ERA', 'WHIP', 'K9', 'BB9', 'K/BB', 'SO', 'BB', 'SV']:
                if col in result_df.columns and col not in display_cols:
                    display_cols.append(col)

            result_df = result_df[display_cols]

            result_df = result_df.merge(people, on='playerID', how='left')
            cols = ['Player Name'] + [
                c for c in result_df.columns
                if c not in ['Player Name', 'playerID']
            ]
            result_df = result_df[cols]

            print(f"\nQuery: {query}")

            if show_all:
                print(f"Showing all {len(result_df)} matching results for {stat_column}")
            else:
                print(f"Showing top {len(result_df)} results for {stat_column}")

            if pre_group_filters:
                print("Pre-group filters:", pre_group_filters)
            if post_group_filters:
                print("Post-group filters:", post_group_filters)

            print()

            return result_df.reset_index(drop=True)

        except Exception as e:
            return f"Error processing query: {str(e)}\nTry rephrasing your question."
