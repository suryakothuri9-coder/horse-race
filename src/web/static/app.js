document.addEventListener('DOMContentLoaded', () => {
    const meetingsContainer = document.getElementById('meetingsContainer');
    const refreshBtn = document.getElementById('refreshBtn');
    const filterHorse = document.getElementById('filterHorse');
    const filterDog = document.getElementById('filterDog');

    let allRaces = [];
    let activeFilters = { horse: true, dog: true };

    // Fetch Races
    async function fetchRaces() {
        meetingsContainer.innerHTML = '<div class="loading">Refreshing data...</div>';
        try {
            const response = await fetch('/api/races');
            if (!response.ok) throw new Error('Network response was not ok');
            allRaces = await response.json();
            renderMeetings();
        } catch (error) {
            console.error('Error fetching races:', error);
            meetingsContainer.innerHTML = '<div class="error">Failed to load races. Is the server running?</div>';
        }
    }

    // Group Races by Course (Meeting)
    function groupRacesByCourse(races) {
        const groups = {};
        races.forEach(race => {
            // Filter Logic
            if (race.sport === 'Horse' && !activeFilters.horse) return;
            if (race.sport === 'Greyhound' && !activeFilters.dog) return;

            if (!groups[race.course]) {
                groups[race.course] = {
                    sport: race.sport,
                    races: []
                };
            }
            groups[race.course].races.push(race);
        });

        // Sort races by time within each meeting
        Object.values(groups).forEach(group => {
            group.races.sort((a, b) => new Date(a.off_time) - new Date(b.off_time));
        });

        return groups;
    }

    // Render Meetings
    function renderMeetings() {
        meetingsContainer.innerHTML = '';
        const grouped = groupRacesByCourse(allRaces);

        const courses = Object.keys(grouped).sort();

        if (courses.length === 0) {
            meetingsContainer.innerHTML = '<div class="no-data">No meetings found matching filters.</div>';
            return;
        }

        courses.forEach(courseName => {
            const meeting = grouped[courseName];
            const meetingCard = document.createElement('div');
            meetingCard.className = `meeting-card ${meeting.sport === 'Horse' ? 'horse-meeting' : 'dog-meeting'}`;

            // Header
            const header = document.createElement('div');
            header.className = 'meeting-header';
            header.innerHTML = `
                <div class="course-name">${courseName}</div>
                <div class="sport-badge">${meeting.sport}</div>
            `;
            meetingCard.appendChild(header);

            // Time Grid
            const timeGrid = document.createElement('div');
            timeGrid.className = 'time-grid';

            meeting.races.forEach(race => {
                const timeStr = new Date(race.off_time).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
                const btn = document.createElement('button');
                btn.className = 'time-chip';
                btn.textContent = timeStr;
                btn.onclick = () => toggleRaceDetails(race, meetingCard, btn);
                timeGrid.appendChild(btn);
            });
            meetingCard.appendChild(timeGrid);

            // Container for Expanded Details (Initially Empty)
            const detailsContainer = document.createElement('div');
            detailsContainer.className = 'race-details-container'; // distinct container
            meetingCard.appendChild(detailsContainer);

            meetingsContainer.appendChild(meetingCard);
        });
    }

    // Toggle Details logic
    function toggleRaceDetails(race, card, clickedBtn) {
        const container = card.querySelector('.race-details-container');
        const allChips = card.querySelectorAll('.time-chip');

        // If clicking already selected, maybe close? Or just do nothing. Let's toggle.
        if (clickedBtn.classList.contains('selected')) {
            clickedBtn.classList.remove('selected');
            container.innerHTML = '';
            return;
        }

        // Deselect others
        allChips.forEach(c => c.classList.remove('selected'));
        clickedBtn.classList.add('selected');

        // Render Runners
        renderRaceDetails(race, container);
    }

    function renderRaceDetails(race, container) {
        let runnersHtml = '<div class="no-runners">No data available</div>';
        let verdictHtml = '';

        if (race.runners && race.runners.length > 0) {
            // Sorting Logic
            let sortedRunners;
            if (race.sport === 'Greyhound') {
                // Sort by Trap (1-6)
                sortedRunners = race.runners.sort((a, b) => (a.trap || 99) - (b.trap || 99));
            } else {
                // Horses: Sort by Market (Low Odds First)
                sortedRunners = race.runners.sort((a, b) => {
                    const priceA = a.forecast_price || 999;
                    const priceB = b.forecast_price || 999;
                    return priceA - priceB;
                });
            }

            // Top 3 for Verdict (based on AI Probability)
            // Clone array to avoiding messing up the sorted display list
            const aiRunners = [...race.runners].sort((a, b) => (b.win_probability || 0) - (a.win_probability || 0));
            const winner = aiRunners[0];
            const second = aiRunners[1];
            const third = aiRunners[2];

            if (winner && winner.win_probability > 0) {
                verdictHtml = `
                    <div class="verdict-box">
                        <div class="verdict-header">Computer Verdict</div>
                        <div class="verdict-row">
                            <span class="v-label">WINNER:</span> 
                            <span class="v-value highlight">${winner.name}</span>
                        </div>
                        ${second ? `
                        <div class="verdict-row">
                            <span class="v-label">FORECAST:</span> 
                            <span class="v-value">${winner.name} & ${second.name}</span>
                        </div>` : ''}
                        ${third ? `
                        <div class="verdict-row">
                            <span class="v-label">TRICAST:</span> 
                            <span class="v-value">${winner.name}, ${second.name} & ${third.name}</span>
                        </div>` : ''}
                    </div>
                `;
            }

            runnersHtml = '<ul class="runners-list">';
            sortedRunners.forEach(runner => {
                const prob = runner.win_probability ? (runner.win_probability * 100).toFixed(1) : 0;
                const isTopPick = runner.win_probability > 0.2; // Threshold for highlighting

                // Format Odds
                const priceDisplay = runner.forecast_price ? runner.forecast_price.toFixed(2) : '-';

                // Trap Color Class for Greyhounds
                let trapClass = '';
                if (race.sport === 'Greyhound' && runner.trap) {
                    trapClass = `trap-${runner.trap}`;
                }

                runnersHtml += `
                    <li class="runner-item">
                        <div class="runner-basic">
                            <div class="cloth-no ${trapClass} ${trapClass ? 'trap-badge' : ''}">${runner.number || runner.trap || ''}</div>
                            <div class="runner-details">
                                <span class="horse-name">${runner.name}</span>
                                <div class="runner-stats">
                                    ${runner.form_string ? `<span>Form: <b>${runner.form_string}</b></span>` : ''}
                                    ${runner.official_rating ? `<span class="stat-box">OR ${runner.official_rating}</span>` : ''}
                                    ${runner.age ? `<span>Age: ${runner.age}</span>` : ''}
                                </div>
                                <div class="runner-stats">
                                    ${runner.jockey ? `<span>J: ${runner.jockey}</span>` : ''}
                                    ${runner.trainer ? `<span>T: ${runner.trainer}</span>` : ''}
                                </div>
                            </div>
                        </div>
                        
                        <div class="runner-market">
                            <span class="odds-btn">${priceDisplay}</span>
                            ${runner.win_probability ? `
                                <div class="ai-badge">
                                    ${isTopPick ? '⭐' : ''} AI: <span class="ai-prob">${prob}%</span>
                                </div>
                            ` : ''}
                        </div>
                    </li>
                `;
            });
            runnersHtml += '</ul>';
        }

        container.innerHTML = `
            <div class="race-panel">
                ${verdictHtml}
                <div class="race-meta">
                    <span>${race.race_name}</span>
                    <span>${race.distance || ''} • ${race.going || 'Good'}</span>
                </div>
                ${runnersHtml}
            </div>
        `;
    }

    // Filter Logic
    function toggleFilter(type) {
        if (type === 'horse') {
            activeFilters.horse = !activeFilters.horse;
            filterHorse.classList.toggle('active', activeFilters.horse);
        } else {
            activeFilters.dog = !activeFilters.dog;
            filterDog.classList.toggle('active', activeFilters.dog);
        }
        renderMeetings();
    }

    // Event Listeners
    refreshBtn.addEventListener('click', fetchRaces);
    filterHorse.addEventListener('click', () => toggleFilter('horse'));
    filterDog.addEventListener('click', () => toggleFilter('dog'));

    // Initial Load
    fetchRaces();
});
