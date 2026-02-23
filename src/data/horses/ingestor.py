from ..ingestor_base import RacingDataIngestor
from ...models.analyst import RaceAnalyst

class HorseRacingIngestor(RacingDataIngestor):
    """
    Specialized ingestor for Horse Racing.
    """
    def get_daily_runners(self):
        """
        Fetches today's racecards and parses them for our model.
        Returns a list of simplified runner objects.
        """
        data = self.get_racecards()
        runners_list = []
        analyst = RaceAnalyst()
        
        if not data or 'races' not in data:
            return []

        for race in data['races']:
            # Filter for Horse Racing only (API might mix them?)
            # Usually we filter by course or type if needed.
            
            # 1. Analyze Race Batch (Normalization happens here)
            raw_runners = race.get('runners', [])
            predictions = analyst.analyze_race(
                raw_runners, 
                {'course': race.get('course')}
            )
            
            # 2. Merge Data
            for i, runner in enumerate(raw_runners):
                runner_data = {
                    'race_id': race.get('race_id'),
                    'course': race.get('course'),
                    'time': race.get('off_time'),
                    'horse_name': runner.get('name'),
                    'jockey': runner.get('jockey'),
                    'trainer': runner.get('trainer'),
                    'weight': runner.get('weight_lbs'),
                    'form': runner.get('form')
                }

                # Apply prediction results (Order preserved)
                if i < len(predictions):
                    pred = predictions[i]
                    runner_data['win_probability'] = pred.get('win_probability')
                    runner_data['insight_text'] = pred.get('insight_text')
                
                runners_list.append(runner_data)
                
        return runners_list
