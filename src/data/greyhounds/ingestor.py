from ..ingestor_base import RacingDataIngestor
from ...models.analyst import RaceAnalyst

class GreyhoundIngestor(RacingDataIngestor):
    """
    Specialized ingestor for Greyhound Racing.
    """
    def get_daily_runners(self):
        """
        Fetches today's racecards and parses them for our model.
        Returns a list of simplified dog objects.
        """
        data = self.get_racecards(sport="greyhound")
        runners_list = []
        analyst = RaceAnalyst()
        
        if not data or 'races' not in data:
            return []

        for race in data['races']:
             # Filter for Greyhound Racing only if API mixes them.
             # Greyhound races often have type='Greyhound' or track specific codes.
            
            # 1. Analyze Race Batch
            raw_runners = race.get('runners', [])
            predictions = analyst.analyze_race(
                raw_runners, 
                {'course': race.get('course'), 'grade': race.get('grade')}
            )
            
            # 2. Merge Data
            for i, runner in enumerate(raw_runners):
                runner_data = {
                    'race_id': race.get('race_id'),
                    'course': race.get('course'),
                    'time': race.get('off_time'),
                    'dog_name': runner.get('name'),
                    'trap': runner.get('trap'),  # Crucial for dogs
                    'grade': race.get('grade'),  # A1, A2 etc.
                    'trainer': runner.get('trainer'),
                    'form': runner.get('form')
                }
                
                # Apply prediction results
                if i < len(predictions):
                    pred = predictions[i]
                    runner_data['win_probability'] = pred.get('win_probability')
                    runner_data['insight_text'] = pred.get('insight_text')
                
                runners_list.append(runner_data)
                
        return runners_list
