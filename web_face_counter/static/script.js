// Mobile Navigation Toggle
const navToggle = document.querySelector('.nav-toggle');
const navMenu = document.querySelector('.nav-menu');

if (navToggle) {
    navToggle.addEventListener('click', () => {
        navMenu.classList.toggle('active');
        navToggle.classList.toggle('active');
    });
}

// Close mobile menu when clicking on a link
document.querySelectorAll('.nav-link').forEach(link => {
    link.addEventListener('click', () => {
        navMenu.classList.remove('active');
        navToggle.classList.remove('active');
    });
});

// Smooth scrolling for anchor links
document.querySelectorAll('a[href^="#"]').forEach(anchor => {
    anchor.addEventListener('click', function (e) {
        e.preventDefault();
        const target = document.querySelector(this.getAttribute('href'));
        if (target) {
            target.scrollIntoView({
                behavior: 'smooth',
                block: 'start'
            });
        }
    });
});

// Add loading state to buttons
document.querySelectorAll('.btn').forEach(button => {
    button.addEventListener('click', function(e) {
        if (this.getAttribute('type') !== 'submit') {
            const originalText = this.innerHTML;
            this.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Loading...';
            this.disabled = true;
            
            // Revert after 3 seconds if not reset by other logic
            setTimeout(() => {
                this.innerHTML = originalText;
                this.disabled = false;
            }, 3000);
        }
    });
});

// Form validation helper
function validateEmail(email) {
    const re = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    return re.test(email);
}

// Auto-hide messages after delay
function autoHideMessage(element, delay = 5000) {
    setTimeout(() => {
        if (element && element.parentNode) {
            element.style.opacity = '0';
            element.style.transition = 'opacity 0.3s ease';
            setTimeout(() => {
                if (element.parentNode) {
                    element.parentNode.removeChild(element);
                }
            }, 300);
        }
    }, delay);
}

// Add intersection observer for fade-in animations
const observerOptions = {
    threshold: 0.1,
    rootMargin: '0px 0px -50px 0px'
};

const observer = new IntersectionObserver((entries) => {
    entries.forEach(entry => {
        if (entry.isIntersecting) {
            entry.target.style.opacity = '1';
            entry.target.style.transform = 'translateY(0)';
        }
    });
}, observerOptions);

// Observe cards for animation
document.addEventListener('DOMContentLoaded', () => {
    const cards = document.querySelectorAll('.card');
    cards.forEach(card => {
        card.style.opacity = '0';
        card.style.transform = 'translateY(20px)';
        card.style.transition = 'opacity 0.6s ease, transform 0.6s ease';
        observer.observe(card);
    });
});

// Video feed error handling
const videoFeed = document.getElementById('videoFeed');
if (videoFeed) {
    videoFeed.addEventListener('error', () => {
        console.log('Video feed error - attempting to reload...');
        setTimeout(() => {
            videoFeed.src = videoFeed.src;
        }, 2000);
    });
}

// Performance monitoring
let lastFrameTime = performance.now();
let frameCount = 0;

function monitorPerformance() {
    const currentTime = performance.now();
    frameCount++;
    
    if (currentTime - lastFrameTime >= 1000) {
        const fps = Math.round((frameCount * 1000) / (currentTime - lastFrameTime));
        console.log(`FPS: ${fps}`);
        frameCount = 0;
        lastFrameTime = currentTime;
    }
    
    requestAnimationFrame(monitorPerformance);
}

// Start performance monitoring if on detection page
if (window.location.pathname.includes('detection')) {
    requestAnimationFrame(monitorPerformance);
}

// Keyboard shortcuts
document.addEventListener('keydown', (e) => {
    // Ctrl/Cmd + S to start detection
    if ((e.ctrlKey || e.metaKey) && e.key === 's') {
        e.preventDefault();
        const startBtn = document.querySelector('.btn-success');
        if (startBtn) startBtn.click();
    }
    
    // Ctrl/Cmd + X to stop detection
    if ((e.ctrlKey || e.metaKey) && e.key === 'x') {
        e.preventDefault();
        const stopBtn = document.querySelector('.btn-danger');
        if (stopBtn) stopBtn.click();
    }
    
    // Escape key to stop detection
    if (e.key === 'Escape') {
        const stopBtn = document.querySelector('.btn-danger');
        if (stopBtn) stopBtn.click();
    }
});

// Add service worker for offline functionality (optional)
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

// Theme preference
function initTheme() {
    const prefersDark = window.matchMedia('(prefers-color-scheme: dark)').matches;
    const savedTheme = localStorage.getItem('theme');
    
    if (savedTheme === 'dark' || (!savedTheme && prefersDark)) {
        document.documentElement.setAttribute('data-theme', 'dark');
    } else {
        document.documentElement.setAttribute('data-theme', 'light');
    }
}

// Initialize theme on load
document.addEventListener('DOMContentLoaded', initTheme);

// Export functions for global use
window.App = {
    validateEmail,
    autoHideMessage,
    initTheme
};

console.log('AI Face Analytics - Scripts loaded successfully!');