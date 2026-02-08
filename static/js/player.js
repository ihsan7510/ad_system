document.addEventListener('DOMContentLoaded', () => {
    let ads = [];
    let currentIndex = 0;
    let settings = {
        motion_enabled: true,
        motion_timeout: 30,
        motion_detected: false,
        bg_color: '#000000'
    };

    let isPlaying = false;
    let playbackTimer = null;
    let statusTimer = null;
    let idleTimer = null;
    let forceStop = false;

    const container = document.getElementById('player-container');

    // 1. Fetch Ads
    async function fetchAds() {
        try {
            const response = await fetch('/api/ads');
            ads = await response.json();
            console.log('Ads loaded:', ads.length);
            if (ads.length > 0 && !isPlaying) {
                // If we were waiting for ads, start now (if motion allows)
                checkStatus();
            }
        } catch (e) {
            console.error('Failed to fetch ads', e);
        }
    }

    // 2. Fetch Status (Motion, Settings)
    async function checkStatus() {
        try {
            const response = await fetch('/api/status');
            const newSettings = await response.json();

            // Detect motion change
            const motionStateChanged = settings.motion_detected !== newSettings.motion_detected;
            const motionEnabledChanged = settings.motion_enabled !== newSettings.motion_enabled;

            settings = newSettings;

            handleState(motionStateChanged || motionEnabledChanged);
        } catch (e) {
            console.error('Status check failed', e);
        }
    }

    // 3. State Management
    function handleState(stateChanged) {
        const shouldPlay = !settings.motion_enabled || settings.motion_detected;

        if (shouldPlay) {
            if (forceStop || !isPlaying) {
                console.log('Starting Playback');
                container.style.opacity = 1;
                forceStop = false;
                if (!isPlaying) startPlayback();
            }
            // Reset idle timer if motion is active
            if (settings.motion_detected) {
                clearTimeout(idleTimer);
                idleTimer = setTimeout(() => {
                    // Logic handled by backend "motion_detected" becoming false
                    // But we can double check here if needed.
                    // For now, rely on backend status.
                }, settings.motion_timeout * 1000);
            }
        } else {
            if (!forceStop) {
                console.log('Stopping Playback (Idle)');
                container.style.opacity = 0;
                forceStop = true;
                // Optionally pause video here
                stopCurrentVideo();
            }
        }
    }

    // 4. Playback Logic
    function startPlayback() {
        if (ads.length === 0) return;
        isPlaying = true;
        showNextAd();
    }

    function showNextAd() {
        if (forceStop) return;

        // Clean up previous
        const currentSlide = container.querySelector('.active');
        if (currentSlide) {
            currentSlide.classList.remove('active');
            setTimeout(() => currentSlide.remove(), 1000); // Remove after fade out
        }

        // Prepare next
        const ad = ads[currentIndex];
        const el = createMediaElement(ad);
        container.appendChild(el);

        // Force reflow
        el.offsetWidth;
        el.classList.add('active');

        // Handle Duration
        let duration = ad.duration * 1000;
        if (ad.type === 'video') {
            // For video, we wait for 'ended' event, but also set a safety timeout
            const video = el;
            video.play().catch(e => console.log('Autoplay blocked', e));
            video.onended = () => {
                currentIndex = (currentIndex + 1) % ads.length;
                showNextAd();
            };
            return; // Don't use setTimeout for video
        }

        // Schedule next
        playbackTimer = setTimeout(() => {
            currentIndex = (currentIndex + 1) % ads.length;
            showNextAd();
        }, duration);
    }

    function createMediaElement(ad) {
        let el;
        if (ad.type === 'video') {
            el = document.createElement('video');
            el.src = ad.url;
            el.muted = true; // Required for autoplay
            el.classList.add('media-slide');
            el.style.objectFit = 'contain';
            el.style.objectFit = 'contain';
        } else if (ad.type === 'ppt') {
            el = document.createElement('div');
            el.classList.add('media-slide');
            el.style.backgroundColor = '#d24726';
            el.style.color = 'white';
            el.style.display = 'flex';
            el.style.justifyContent = 'center';
            el.style.alignItems = 'center';
            el.style.flexDirection = 'column';
            el.innerHTML = `
                <div style="font-size: 80px;">📊</div>
                <h1 style="font-size: 40px; margin: 20px 0;">PPTX Loaded</h1>
                <p>Native PPTX rendering not supported.</p>
                <p>Please convert to MP4 or Image.</p>
            `;
        } else {
            el = document.createElement('img');
            el.src = ad.url;
            el.classList.add('media-slide');
        }
        return el;
    }

    function stopCurrentVideo() {
        const video = container.querySelector('video');
        if (video) video.pause();
    }

    // Initialization
    fetchAds();
    checkStatus();

    // Polls
    setInterval(checkStatus, 2000); // Check motion every 2s
    setInterval(fetchAds, 30000);   // Refresh playlist every 30s
});
