// Enhanced JavaScript for Sentiment Analyzer

class SentimentAnalyzer {
    constructor() {
        this.initializeEventListeners();
        this.initializeCharts();
    // Check API status for services availability
    this.checkApiStatus();
        this.loadingModal = null;
        this.currentResults = null;
        this.sessionStats = {
            totalAnalyzed: 0,
            positive: 0,
            negative: 0,
            neutral: 0
        };
        this.initializeEnhancedFeatures();
    }
    
    initializeEventListeners() {
        // Data collection form
        const dataForm = document.getElementById('dataCollectionForm');
        if (dataForm) {
            dataForm.addEventListener('submit', (e) => {
                e.preventDefault();
                this.collectAndAnalyzeData();
            });
        }
        
        // Quick analysis form
        const quickForm = document.getElementById('quickAnalysisForm');
        if (quickForm) {
            quickForm.addEventListener('submit', (e) => {
                e.preventDefault();
                this.quickAnalyze();
            });
        }
        
        // Enhanced keyboard shortcuts
        document.addEventListener('keydown', (e) => {
            if ((e.ctrlKey || e.metaKey) && e.key === 'Enter') {
                const activeElement = document.activeElement;
                if (activeElement && activeElement.form) {
                    const submitButton = activeElement.form.querySelector('button[type="submit"]');
                    if (submitButton && !submitButton.disabled) {
                        submitButton.click();
                    }
                }
            }
            
            if (e.key === 'Escape') {
                this.closeAllModals();
            }
            
            if ((e.ctrlKey || e.metaKey) && e.key === 'e') {
                e.preventDefault();
                document.getElementById('keyword').focus();
            }
        });
    }
    
    initializeEnhancedFeatures() {
        // Character counter for textarea
        const quickText = document.getElementById('quickText');
        const charCount = document.getElementById('charCount');
        
        if (quickText && charCount) {
            quickText.addEventListener('input', function() {
                charCount.textContent = this.value.length;
                if (this.value.length > 1000) {
                    charCount.classList.add('text-danger');
                } else {
                    charCount.classList.remove('text-danger');
                }
            });
        }
        
        // Enhanced form animations
        document.querySelectorAll('.enhanced-input, .enhanced-textarea').forEach(input => {
            input.addEventListener('focus', function() {
                this.closest('.mb-3, .mb-4')?.classList.add('input-focused');
            });
            
            input.addEventListener('blur', function() {
                this.closest('.mb-3, .mb-4')?.classList.remove('input-focused');
            });
        });
        
        // Animate cards on scroll
        const observer = new IntersectionObserver((entries) => {
            entries.forEach((entry, index) => {
                if (entry.isIntersecting) {
                    setTimeout(() => {
                        entry.target.classList.add('animate-in');
                    }, index * 100);
                }
            });
        }, { threshold: 0.1 });
        
        document.querySelectorAll('.animate-card').forEach(card => {
            observer.observe(card);
        });
        
        // Initialize range sliders
        this.initializeRangeSliders();
        
        // Load saved theme
        this.loadSavedTheme();
    }
    
    initializeRangeSliders() {
        const ranges = ['twitterLimit', 'redditLimit'];
        ranges.forEach(rangeId => {
            const range = document.getElementById(rangeId);
            if (range) {
                this.updateRangeBackground(range);
                range.addEventListener('input', () => {
                    this.updateRangeBackground(range);
                });
            }
        });
    }
    
    updateRangeBackground(range) {
        const percentage = (range.value - range.min) / (range.max - range.min) * 100;
        range.style.background = `linear-gradient(to right, #667eea 0%, #667eea ${percentage}%, rgba(255,255,255,0.2) ${percentage}%, rgba(255,255,255,0.2) 100%)`;
    }
    
    initializeCharts() {
        // Enhanced Sentiment Distribution Chart
        const sentimentCtx = document.getElementById('sentimentChart');
        if (sentimentCtx) {
            this.sentimentChart = new Chart(sentimentCtx, {
                type: 'doughnut',
                data: {
                    labels: ['Positive', 'Negative', 'Neutral'],
                    datasets: [{
                        data: [0, 0, 0],
                        backgroundColor: [
                            'rgba(16, 185, 129, 0.8)',
                            'rgba(239, 68, 68, 0.8)',
                            'rgba(245, 158, 11, 0.8)'
                        ],
                        borderColor: [
                            'rgba(16, 185, 129, 1)',
                            'rgba(239, 68, 68, 1)',
                            'rgba(245, 158, 11, 1)'
                        ],
                        borderWidth: 2,
                        hoverOffset: 8
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: {
                        legend: {
                            position: 'bottom',
                            labels: {
                                padding: 20,
                                usePointStyle: true,
                                font: {
                                    size: 12,
                                    weight: '600'
                                },
                                color: 'rgba(255, 255, 255, 0.8)'
                            }
                        },
                        tooltip: {
                            backgroundColor: 'rgba(0, 0, 0, 0.8)',
                            titleColor: 'white',
                            bodyColor: 'white',
                            borderColor: 'rgba(255, 255, 255, 0.2)',
                            borderWidth: 1,
                            cornerRadius: 8,
                            callbacks: {
                                label: (context) => {
                                    const total = context.dataset.data.reduce((a, b) => a + b, 0);
                                    const percentage = total > 0 ? ((context.parsed / total) * 100).toFixed(1) : 0;
                                    return `${context.label}: ${context.parsed} (${percentage}%)`;
                                }
                            }
                        }
                    },
                    animation: {
                        animateRotate: true,
                        duration: 1500,
                        easing: 'easeInOutQuart'
                    }
                }
            });
        }
        
        // Enhanced Platform Comparison Chart
        const platformCtx = document.getElementById('platformChart');
        if (platformCtx) {
            this.platformChart = new Chart(platformCtx, {
                type: 'bar',
                data: {
                    labels: ['Twitter', 'Reddit'],
                    datasets: [
                        {
                            label: 'Positive',
                            data: [0, 0],
                            backgroundColor: 'rgba(16, 185, 129, 0.8)',
                            borderColor: 'rgba(16, 185, 129, 1)',
                            borderWidth: 1,
                            borderRadius: 6,
                            borderSkipped: false
                        },
                        {
                            label: 'Negative',
                            data: [0, 0],
                            backgroundColor: 'rgba(239, 68, 68, 0.8)',
                            borderColor: 'rgba(239, 68, 68, 1)',
                            borderWidth: 1,
                            borderRadius: 6,
                            borderSkipped: false
                        },
                        {
                            label: 'Neutral',
                            data: [0, 0],
                            backgroundColor: 'rgba(245, 158, 11, 0.8)',
                            borderColor: 'rgba(245, 158, 11, 1)',
                            borderWidth: 1,
                            borderRadius: 6,
                            borderSkipped: false
                        }
                    ]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    scales: {
                        x: {
                            stacked: true,
                            grid: {
                                color: 'rgba(255, 255, 255, 0.1)'
                            },
                            ticks: {
                                color: 'rgba(255, 255, 255, 0.8)',
                                font: {
                                    weight: '600'
                                }
                            }
                        },
                        y: {
                            stacked: true,
                            beginAtZero: true,
                            grid: {
                                color: 'rgba(255, 255, 255, 0.1)'
                            },
                            ticks: {
                                color: 'rgba(255, 255, 255, 0.8)'
                            }
                        }
                    },
                    plugins: {
                        legend: {
                            position: 'top',
                            labels: {
                                color: 'rgba(255, 255, 255, 0.8)',
                                usePointStyle: true,
                                font: {
                                    weight: '600'
                                }
                            }
                        },
                        tooltip: {
                            backgroundColor: 'rgba(0, 0, 0, 0.8)',
                            titleColor: 'white',
                            bodyColor: 'white',
                            borderColor: 'rgba(255, 255, 255, 0.2)',
                            borderWidth: 1,
                            cornerRadius: 8
                        }
                    },
                    animation: {
                        duration: 1500,
                        easing: 'easeInOutQuart'
                    }
                }
            });
        }
    }
    
    async collectAndAnalyzeData() {
        const keyword = document.getElementById('keyword').value.trim();
        const platforms = [];
        
        if (document.getElementById('twitter').checked) platforms.push('twitter');
        if (document.getElementById('reddit').checked) platforms.push('reddit');
        
        if (!keyword) {
            this.showEnhancedAlert('Please enter a keyword to search for', 'warning');
            return;
        }
        
        if (platforms.length === 0) {
            this.showEnhancedAlert('Please select at least one platform', 'warning');
            return;
        }
        
        const twitterLimit = parseInt(document.getElementById('twitterLimit').value) || 50;
        const redditLimit = parseInt(document.getElementById('redditLimit').value) || 50;
        
        // Get selected subreddits
        const subredditSelect = document.getElementById('subreddits');
        const selectedOptions = Array.from(subredditSelect.selectedOptions);
        const subreddits = selectedOptions.map(option => option.value);
        
        this.showLoadingState('dataCollectionForm', true);
        this.showEnhancedAlert('Collecting and analyzing data...', 'info');
        
        try {
            const response = await fetch('/collect-data', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    keyword: keyword,
                    platforms: platforms,
                    // match backend expected payload keys
                    twitter_limit: twitterLimit,
                    reddit_limit: redditLimit,
                    subreddits: subreddits
                })
            });
            
            const data = await response.json();
            
            if (response.ok) {
                this.processAnalysisResults(data);
                this.showEnhancedAlert(
                    `Successfully analyzed ${(data.total_collected ?? (data?.data?.twitter?.length||0) + (data?.data?.reddit?.length||0))} items for "${keyword}"!`, 
                    'success'
                );
            } else {
                this.showEnhancedAlert(data.error || 'Failed to collect data', 'danger');
            }
        } catch (error) {
            console.error('Error collecting data:', error);
            this.showEnhancedAlert('Network error occurred while collecting data', 'danger');
        } finally {
            this.showLoadingState('dataCollectionForm', false);
        }
    }
    
    async quickAnalyze() {
        const text = document.getElementById('quickText').value.trim();
        
        if (!text) {
            this.showEnhancedAlert('Please enter text to analyze', 'warning');
            return;
        }
        
        if (text.length > 2000) {
            this.showEnhancedAlert('Text is too long. Please limit to 2000 characters.', 'warning');
            return;
        }
        
        this.showLoadingState('quickAnalysisForm', true);
        
        try {
            const response = await fetch('/analyze', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    text: text
                })
            });
            
            const data = await response.json();
            
            if (response.ok) {
                this.displayEnhancedQuickResult(data);
                this.updateSessionStats(data.sentiment);
            } else {
                this.showEnhancedAlert(data.error || 'Analysis failed', 'danger');
            }
        } catch (error) {
            console.error('Error in quick analysis:', error);
            this.showEnhancedAlert('Network error occurred during analysis', 'danger');
        } finally {
            this.showLoadingState('quickAnalysisForm', false);
        }
    }
    
    displayEnhancedQuickResult(result) {
        const resultDiv = document.getElementById('quickResult');
        const sentimentIcon = document.getElementById('sentimentIcon');
        const sentimentBadge = document.getElementById('quickSentiment');
        const confidenceText = document.getElementById('quickConfidenceText');
        const confidenceFill = document.getElementById('quickConfidence');
        
        // Update sentiment icon and badge
        const icons = {
            positive: 'fas fa-smile',
            negative: 'fas fa-frown', 
            neutral: 'fas fa-meh'
        };
        
        const colors = {
            positive: 'rgba(16, 185, 129, 1)',
            negative: 'rgba(239, 68, 68, 1)',
            neutral: 'rgba(245, 158, 11, 1)'
        };
        
        sentimentIcon.className = icons[result.sentiment] || 'fas fa-meh';
        sentimentIcon.parentElement.style.background = `linear-gradient(135deg, ${colors[result.sentiment]}, ${colors[result.sentiment]}dd)`;
        
        sentimentBadge.textContent = result.sentiment.toUpperCase();
        sentimentBadge.className = `sentiment-badge sentiment-${result.sentiment}`;
        
        // Update confidence display
        const confidence = (result.confidence * 100).toFixed(1);
        confidenceText.textContent = `${confidence}%`;
        
        // Animate confidence bar
        setTimeout(() => {
            confidenceFill.style.width = `${confidence}%`;
            confidenceFill.style.background = `linear-gradient(90deg, ${colors[result.sentiment]}, ${colors[result.sentiment]}aa)`;
        }, 100);
        
        // Update probability breakdown
        const probs = result.probabilities;
        this.updateProbabilityBar('probPositive', 'probPositiveText', probs.positive * 100);
        this.updateProbabilityBar('probNegative', 'probNegativeText', probs.negative * 100);
        this.updateProbabilityBar('probNeutral', 'probNeutralText', probs.neutral * 100);
        
        // Show result with animation
        resultDiv.style.display = 'block';
        resultDiv.classList.add('bounce-in');
    }
    
    updateProbabilityBar(fillId, textId, percentage) {
        const fill = document.getElementById(fillId);
        const text = document.getElementById(textId);
        
        if (fill && text) {
            setTimeout(() => {
                fill.style.width = `${percentage.toFixed(1)}%`;
                text.textContent = `${percentage.toFixed(1)}%`;
            }, 200);
        }
    }
    
    processAnalysisResults(data) {
        if (!data.data) return;
        
    const analysisData = data.data;
    const summary = data.summary || analysisData?.summary || {};
        
        this.currentResults = data;
        
        // Update summary statistics with animations
    // Backend returns counts under summary keys; fallback if field names differ
    const totalAnalyzed = summary.total_items || summary.total_analyzed || ((analysisData?.twitter?.length||0) + (analysisData?.reddit?.length||0));
    this.animateCounter('totalCount', totalAnalyzed || 0);
        this.animateCounter('positiveCount', summary.positive || 0);
        this.animateCounter('negativeCount', summary.negative || 0);
        this.animateCounter('neutralCount', summary.neutral || 0);
        
        // Update percentages
    const total = totalAnalyzed || 1;
        document.getElementById('positivePercent').textContent = `${((summary.positive / total) * 100).toFixed(1)}%`;
        document.getElementById('negativePercent').textContent = `${((summary.negative / total) * 100).toFixed(1)}%`;
        document.getElementById('neutralPercent').textContent = `${((summary.neutral / total) * 100).toFixed(1)}%`;
        
        // Show sections with staggered animation
        setTimeout(() => {
            document.getElementById('summaryStats').style.display = 'block';
            document.getElementById('summaryStats').classList.add('fade-in');
        }, 200);
        
        setTimeout(() => {
            document.getElementById('chartsSection').style.display = 'block';
            document.getElementById('chartsSection').classList.add('fade-in');
        }, 400);
        
        setTimeout(() => {
            document.getElementById('resultsDisplay').style.display = 'block';
            document.getElementById('resultsDisplay').classList.add('fade-in');
        }, 600);
        
        // Update charts with animation
        this.updateChartsWithAnimation({
            summary: {
                positive: summary.positive||0,
                negative: summary.negative||0,
                neutral: summary.neutral||0
            },
            twitter: analysisData.twitter||[],
            reddit: analysisData.reddit||[]
        });
        
        // Update results display
        this.updateEnhancedResults(analysisData, data.keyword);
        
        // Update session stats
        this.sessionStats.totalAnalyzed += totalAnalyzed || 0;
        this.sessionStats.positive += summary.positive || 0;
        this.sessionStats.negative += summary.negative || 0;
        this.sessionStats.neutral += summary.neutral || 0;
        this.updateSessionStatsDisplay();
    }
    
    animateCounter(elementId, targetValue) {
        const element = document.getElementById(elementId);
        if (!element) return;
        
        const startValue = 0;
        const duration = 1500;
        const startTime = performance.now();
        
        const animate = (currentTime) => {
            const elapsed = currentTime - startTime;
            const progress = Math.min(elapsed / duration, 1);
            const easeOutQuart = 1 - Math.pow(1 - progress, 4);
            const currentValue = Math.floor(startValue + (targetValue - startValue) * easeOutQuart);
            
            element.textContent = currentValue;
            
            if (progress < 1) {
                requestAnimationFrame(animate);
            } else {
                element.textContent = targetValue;
            }
        };
        
        requestAnimationFrame(animate);
    }
    
    updateChartsWithAnimation(analysisData) {
    const summary = analysisData.summary;
        
        // Update sentiment distribution chart
        if (this.sentimentChart) {
            this.sentimentChart.data.datasets[0].data = [
                summary.positive || 0,
                summary.negative || 0,
                summary.neutral || 0
            ];
            this.sentimentChart.update('active');
        }
        
        // Update platform comparison chart
        if (this.platformChart) {
            const twitterData = this.calculatePlatformSentiment(analysisData.twitter || []);
            const redditData = this.calculatePlatformSentiment(analysisData.reddit || []);
            
            this.platformChart.data.datasets[0].data = [twitterData.positive, redditData.positive];
            this.platformChart.data.datasets[1].data = [twitterData.negative, redditData.negative];
            this.platformChart.data.datasets[2].data = [twitterData.neutral, redditData.neutral];
            this.platformChart.update('active');
        }
    }
    
    calculatePlatformSentiment(platformData) {
        const counts = { positive: 0, negative: 0, neutral: 0 };
        
        if (Array.isArray(platformData)) {
            platformData.forEach(item => {
                if (item.sentiment && counts.hasOwnProperty(item.sentiment)) {
                    counts[item.sentiment]++;
                }
            });
        }
        
        return counts;
    }
    
    updateEnhancedResults(analysisData, keyword) {
    const resultsDiv = document.getElementById('recentResults');
        
        // Combine and sort all results
        const allResults = [
            ...(analysisData.twitter || []),
            ...(analysisData.reddit || [])
        ].sort((a, b) => (b.confidence || 0) - (a.confidence || 0));
        
        if (allResults.length === 0) {
            resultsDiv.innerHTML = `
                <div class="empty-state text-center py-5">
                    <i class="fas fa-search fa-3x text-muted mb-3"></i>
                    <h5 class="text-muted">No Results Found</h5>
                    <p class="text-muted">No data was collected for "${keyword}". Try different keywords or check API connections.</p>
                </div>
            `;
            return;
        }
        
        let html = `
            <div class="results-summary mb-4">
                <h6 class="mb-2">
                    <i class="fas fa-chart-bar me-2"></i>
                    Results for "${keyword}" (${allResults.length} items)
                </h6>
            </div>
        `;
        
        // Show top 20 results with enhanced display
        allResults.slice(0, 20).forEach((item, index) => {
            const text = item.text || item.title || 'No content available';
            const displayText = text.length > 300 ? text.substring(0, 300) + '...' : text;
            const confidence = ((item.confidence || 0) * 100).toFixed(1);
            const platform = item.platform || (item.subreddit ? 'reddit' : (item.like_count!=null ? 'twitter' : 'unknown'));
            const sentiment = item.sentiment || 'neutral';
            
            const platformIcons = {
                twitter: 'fab fa-twitter text-info',
                reddit: 'fab fa-reddit text-danger'
            };
            
            const sentimentColors = {
                positive: 'success',
                negative: 'danger',
                neutral: 'warning'
            };
            
            html += `
                <div class="result-item fade-in" data-sentiment="${sentiment}" style="animation-delay: ${index * 50}ms">
                    <div class="d-flex justify-content-between align-items-start mb-3">
                        <div class="platform-info">
                            <i class="${platformIcons[platform] || 'fas fa-globe text-secondary'}"></i>
                            <span class="ms-2 fw-bold text-capitalize">${platform}</span>
                            ${item.subreddit ? `<span class="text-muted ms-2">r/${item.subreddit}</span>` : ''}
                        </div>
                        <div class="sentiment-info text-end">
                            <span class="badge bg-${sentimentColors[sentiment]} mb-1">${sentiment.toUpperCase()}</span>
                            <div class="confidence-mini">
                                <small class="text-muted">${confidence}% confidence</small>
                            </div>
                        </div>
                    </div>
                    
                    <div class="result-content mb-3">
                        <p class="mb-2">${this.escapeHtml(displayText)}</p>
                    </div>
                    
                    <div class="result-meta d-flex justify-content-between align-items-center">
                        <div class="engagement-stats">
                            ${this.getEngagementStats(item)}
                        </div>
                        <div class="result-actions">
                            <button class="btn btn-sm btn-outline-light" onclick="copyToClipboard('${this.escapeHtml(text).replace(/'/g, "\\'")}')">
                                <i class="fas fa-copy"></i>
                            </button>
                        </div>
                    </div>
                </div>
            `;
        });
        
        if (allResults.length > 20) {
            html += `
                <div class="text-center mt-4">
                    <button class="btn btn-outline-light" onclick="loadMoreResults()">
                        <i class="fas fa-plus me-2"></i>
                        Load More Results (${allResults.length - 20} remaining)
                    </button>
                </div>
            `;
        }
        
        resultsDiv.innerHTML = html;
    }
    
    getEngagementStats(item) {
        if (item.platform === 'twitter') {
            return `
                <small class="text-muted">
                    <i class="fas fa-heart me-1"></i>${item.like_count || 0}
                    <i class="fas fa-retweet ms-2 me-1"></i>${item.retweet_count || 0}
                    <i class="fas fa-reply ms-2 me-1"></i>${item.reply_count || 0}
                </small>
            `;
        } else if (item.platform === 'reddit') {
            return `
                <small class="text-muted">
                    <i class="fas fa-arrow-up me-1"></i>${item.score || 0}
                    <i class="fas fa-comments ms-2 me-1"></i>${item.num_comments || 0}
                </small>
            `;
        }
        return '';
    }
    
    async checkApiStatus() {
        try {
            const response = await fetch('/api-status');
            const data = await response.json();
            this.displayEnhancedApiStatus(data.api_status || {});
        } catch (error) {
            console.error('Error checking API status:', error);
            this.displayEnhancedApiStatus({
                twitter: false,
                reddit: false,
                sentiment_model: false
            });
        }
    }
    
    displayEnhancedApiStatus(status) {
        const statusDiv = document.getElementById('apiStatus');
        
        const services = [
            { name: 'Twitter API', key: 'twitter', icon: 'fab fa-twitter', color: '#1da1f2' },
            { name: 'Reddit API', key: 'reddit', icon: 'fab fa-reddit', color: '#ff4500' },
            { name: 'AI Model', key: 'sentiment_model', icon: 'fas fa-brain', color: '#667eea' }
        ];
        
        let html = '';
        services.forEach(service => {
            const isOnline = status[service.key];
            const statusClass = isOnline ? 'status-online' : 'status-offline';
            const statusText = isOnline ? 'Connected' : 'Disconnected';
            
            html += `
                <div class="status-item">
                    <div class="d-flex align-items-center">
                        <i class="${service.icon} me-2" style="color: ${service.color}"></i>
                        <span class="fw-bold">${service.name}</span>
                    </div>
                    <div class="d-flex align-items-center">
                        <span class="status-indicator ${statusClass}"></span>
                        <span class="ms-2 small">${statusText}</span>
                    </div>
                </div>
            `;
        });
        
        statusDiv.innerHTML = html;
    }
    
    updateSessionStats(sentiment) {
        this.sessionStats.totalAnalyzed++;
        if (sentiment && this.sessionStats.hasOwnProperty(sentiment)) {
            this.sessionStats[sentiment]++;
        }
        this.updateSessionStatsDisplay();
    }
    
    updateSessionStatsDisplay() {
        Object.keys(this.sessionStats).forEach(key => {
            const element = document.getElementById(`total${key.charAt(0).toUpperCase() + key.slice(1)}`);
            if (element) {
                element.textContent = this.sessionStats[key];
            }
        });
    }
    
    showLoadingState(formId, loading) {
        const form = document.getElementById(formId);
        const button = form.querySelector('button[type="submit"]');
        const btnText = button.querySelector('.btn-text');
        const btnLoading = button.querySelector('.btn-loading');
        
        if (loading) {
            button.disabled = true;
            btnText.classList.add('d-none');
            btnLoading.classList.remove('d-none');
            form.classList.add('loading');
        } else {
            button.disabled = false;
            btnText.classList.remove('d-none');
            btnLoading.classList.add('d-none');
            form.classList.remove('loading');
        }
    }
    
    showEnhancedAlert(message, type = 'info', duration = 5000) {
        const alertContainer = document.getElementById('alertContainer') || document.body;
        const alertId = 'alert-' + Date.now();
        
        const icons = {
            success: 'fas fa-check-circle',
            danger: 'fas fa-exclamation-triangle',
            warning: 'fas fa-exclamation-circle',
            info: 'fas fa-info-circle'
        };
        
        const alertHtml = `
            <div class="alert alert-${type} alert-dismissible fade show enhanced-alert" role="alert" id="${alertId}">
                <i class="${icons[type]} me-2"></i>
                ${message}
                <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
            </div>
        `;
        
        alertContainer.insertAdjacentHTML('afterbegin', alertHtml);
        
        // Auto-dismiss
        setTimeout(() => {
            const alert = document.getElementById(alertId);
            if (alert) {
                const bsAlert = bootstrap.Alert.getOrCreateInstance(alert);
                bsAlert.close();
            }
        }, duration);
    }
    
    closeAllModals() {
        document.querySelectorAll('.modal.show').forEach(modal => {
            const bsModal = bootstrap.Modal.getInstance(modal);
            if (bsModal) {
                bsModal.hide();
            }
        });
    }
    
    loadSavedTheme() {
        const savedTheme = localStorage.getItem('theme');
        if (savedTheme === 'dark') {
            document.body.classList.add('dark-theme');
        }
    }
    
    escapeHtml(text) {
        const div = document.createElement('div');
        div.textContent = text;
        return div.innerHTML;
    }
}

// Global utility functions
function updateRangeValue(rangeId, valueId) {
    const range = document.getElementById(rangeId);
    const value = document.getElementById(valueId);
    if (range && value) {
        value.textContent = range.value;
        
        // Update background
        const percentage = (range.value - range.min) / (range.max - range.min) * 100;
        range.style.background = `linear-gradient(to right, #667eea 0%, #667eea ${percentage}%, rgba(255,255,255,0.2) ${percentage}%, rgba(255,255,255,0.2) 100%)`;
    }
}

function checkApiStatus() {
    if (window.sentimentAnalyzer) {
        window.sentimentAnalyzer.checkApiStatus();
    }
}

function exportResults() {
    if (window.sentimentAnalyzer && window.sentimentAnalyzer.currentResults) {
        const data = {
            timestamp: new Date().toISOString(),
            results: window.sentimentAnalyzer.currentResults,
            sessionStats: window.sentimentAnalyzer.sessionStats
        };
        
        const blob = new Blob([JSON.stringify(data, null, 2)], {type: 'application/json'});
        const url = URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `sentiment_analysis_${new Date().toISOString().split('T')[0]}.json`;
        document.body.appendChild(a);
        a.click();
        document.body.removeChild(a);
        URL.revokeObjectURL(url);
        
        window.sentimentAnalyzer.showEnhancedAlert('Results exported successfully!', 'success');
    } else {
        window.sentimentAnalyzer?.showEnhancedAlert('No results to export', 'warning');
    }
}

function showHistory() {
    const modalEl = document.getElementById('historyModal');
    const content = document.getElementById('historyContent');
    if (!modalEl || !content) return;

    const modal = new bootstrap.Modal(modalEl);
    modal.show();

    // Load history from backend
    content.innerHTML = '<div class="text-center py-4"><div class="spinner-border text-primary"></div><p class="mt-2">Loading history...</p></div>';
    fetch('/history')
        .then(res => res.json())
        .then(data => {
            const items = data.history || [];
            if (!items.length) {
                content.innerHTML = '<div class="text-center text-muted py-4">No history yet.</div>';
                return;
            }
            const html = items.slice(-50).reverse().map((item) => {
                const sentiment = item.sentiment || 'neutral';
                const confidence = ((item.confidence || 0) * 100).toFixed(1);
                const text = (item.text || '').toString();
                const safe = window.sentimentAnalyzer?.escapeHtml(text) || text;
                return `
                    <div class="result-item" data-sentiment="${sentiment}">
                        <div class="d-flex justify-content-between">
                            <span class="badge bg-${sentiment === 'positive' ? 'success' : sentiment === 'negative' ? 'danger' : 'warning'}">${sentiment.toUpperCase()}</span>
                            <small class="text-muted">${confidence}%</small>
                        </div>
                        <p class="mt-2 mb-0">${safe}</p>
                    </div>`;
            }).join('');
            content.innerHTML = `<div class="results-container">${html}</div>`;
        })
        .catch(() => {
            content.innerHTML = '<div class="text-center text-danger py-4">Failed to load history.</div>';
        });
}

function filterResults(sentiment) {
    const results = document.querySelectorAll('.result-item');
    const buttons = document.querySelectorAll('.results-controls .btn');
    
    // Update button states
    buttons.forEach(btn => btn.classList.remove('active'));
    event.target.classList.add('active');
    
    // Filter results with animation
    results.forEach((item, index) => {
        if (sentiment === 'all' || item.dataset.sentiment === sentiment) {
            item.style.display = 'block';
            item.style.animationDelay = `${index * 50}ms`;
            item.classList.add('fade-in');
        } else {
            item.style.display = 'none';
            item.classList.remove('fade-in');
        }
    });
}

function toggleFullscreen(elementId) {
    const element = document.getElementById(elementId);
    if (element) {
        if (document.fullscreenElement) {
            document.exitFullscreen();
        } else {
            element.requestFullscreen?.();
        }
    }
}

function downloadChart(chartId) {
    const canvas = document.getElementById(chartId);
    if (canvas) {
        const url = canvas.toDataURL('image/png');
        const a = document.createElement('a');
        a.href = url;
        a.download = `${chartId}_${new Date().toISOString().split('T')[0]}.png`;
        a.click();
        
        window.sentimentAnalyzer?.showEnhancedAlert('Chart downloaded successfully!', 'success');
    }
}

function copyToClipboard(text) {
    navigator.clipboard.writeText(text).then(() => {
        window.sentimentAnalyzer?.showEnhancedAlert('Text copied to clipboard!', 'success', 2000);
    }).catch(() => {
        window.sentimentAnalyzer?.showEnhancedAlert('Failed to copy text', 'danger', 2000);
    });
}

function toggleFabMenu() {
    const menu = document.getElementById('fabMenu');
    if (menu) {
        menu.classList.toggle('active');
    }
}

function scrollToTop() {
    window.scrollTo({top: 0, behavior: 'smooth'});
}

function toggleTheme() {
    document.body.classList.toggle('dark-theme');
    const isDark = document.body.classList.contains('dark-theme');
    localStorage.setItem('theme', isDark ? 'dark' : 'light');
    
    // Update FAB icon
    const themeIcon = document.querySelector('.fab[onclick="toggleTheme()"] i');
    if (themeIcon) {
        themeIcon.className = isDark ? 'fas fa-sun' : 'fas fa-moon';
    }
}

function showKeyboardShortcuts() {
    const shortcuts = `
        Keyboard Shortcuts:
        
        • Ctrl/Cmd + Enter: Submit active form
        • Escape: Close modals
        • Ctrl/Cmd + E: Focus search input
        • Scroll: Animate cards into view
    `;
    
    window.sentimentAnalyzer?.showEnhancedAlert(shortcuts, 'info', 8000);
}

// Initialize the application
document.addEventListener('DOMContentLoaded', () => {
    window.sentimentAnalyzer = new SentimentAnalyzer();
});

// Service worker registration for PWA capabilities
if ('serviceWorker' in navigator) {
    window.addEventListener('load', () => {
        navigator.serviceWorker.register('/sw.js')
            .then(registration => {
                console.log('SW registered: ', registration);
            })
            .catch(registrationError => {
                console.log('SW registration failed: ', registrationError);
            });
    });
}