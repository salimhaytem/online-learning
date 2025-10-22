// Fonctions JavaScript principales

document.addEventListener('DOMContentLoaded', function() {
    // Auto-hide des messages d'alerte
    const alerts = document.querySelectorAll('.alert');
    alerts.forEach(alert => {
        setTimeout(() => {
            alert.style.opacity = '0';
            setTimeout(() => {
                alert.remove();
            }, 300);
        }, 5000);
    });

    // Gestion des dropdowns
    const dropdowns = document.querySelectorAll('.dropdown');
    dropdowns.forEach(dropdown => {
        const button = dropdown.querySelector('.dropdown-toggle');
        const menu = dropdown.querySelector('.dropdown-menu');
        
        if (button && menu) {
            button.addEventListener('click', (e) => {
                e.preventDefault();
                menu.classList.toggle('hidden');
            });
            
            // Fermer le dropdown en cliquant ailleurs
            document.addEventListener('click', (e) => {
                if (!dropdown.contains(e.target)) {
                    menu.classList.add('hidden');
                }
            });
        }
    });

    // Gestion des filtres de cours
    const filterForm = document.getElementById('filter-form');
    if (filterForm) {
        const filterInputs = filterForm.querySelectorAll('select, input[type="text"]');
        filterInputs.forEach(input => {
            input.addEventListener('change', () => {
                filterForm.submit();
            });
        });
    }

    // Confirmation de suppression
    const deleteButtons = document.querySelectorAll('.delete-confirm');
    deleteButtons.forEach(button => {
        button.addEventListener('click', (e) => {
            if (!confirm('Êtes-vous sûr de vouloir supprimer cet élément ?')) {
                e.preventDefault();
            }
        });
    });

    // Timer pour les quiz
    const quizTimer = document.getElementById('quiz-timer');
    if (quizTimer) {
        const timeLimit = parseInt(quizTimer.dataset.timeLimit) * 60; // en secondes
        startQuizTimer(timeLimit);
    }

    // Gestion des questions de quiz
    initQuizQuestions();
});

// Timer pour les quiz
function startQuizTimer(timeLimit) {
    let timeLeft = timeLimit;
    const timerDisplay = document.getElementById('timer-display');
    
    const timer = setInterval(() => {
        const minutes = Math.floor(timeLeft / 60);
        const seconds = timeLeft % 60;
        
        timerDisplay.textContent = `${minutes.toString().padStart(2, '0')}:${seconds.toString().padStart(2, '0')}`;
        
        if (timeLeft <= 300) { // 5 minutes restantes
            timerDisplay.classList.add('text-red-600');
        }
        
        if (timeLeft <= 0) {
            clearInterval(timer);
            alert('Temps écoulé ! Le quiz va être soumis automatiquement.');
            document.getElementById('quiz-form').submit();
        }
        
        timeLeft--;
    }, 1000);
}

// Gestion des questions de quiz
function initQuizQuestions() {
    const questionContainers = document.querySelectorAll('.quiz-question');
    
    questionContainers.forEach(container => {
        const choices = container.querySelectorAll('.quiz-choice');
        
        choices.forEach(choice => {
            choice.addEventListener('click', () => {
                // Déselectionner les autres choix
                choices.forEach(c => c.classList.remove('selected'));
                // Sélectionner le choix actuel
                choice.classList.add('selected');
                
                // Cocher le radio button
                const radio = choice.querySelector('input[type="radio"]');
                if (radio) {
                    radio.checked = true;
                }
            });
        });
    });
}

// Fonction pour afficher/masquer le contenu
function toggleContent(elementId) {
    const element = document.getElementById(elementId);
    if (element) {
        element.classList.toggle('hidden');
    }
}

// Fonction pour copier du texte
function copyToClipboard(text) {
    navigator.clipboard.writeText(text).then(() => {
        showNotification('Copié dans le presse-papier !', 'success');
    });
}

// Fonction pour afficher des notifications
function showNotification(message, type = 'info') {
    const notification = document.createElement('div');
    notification.className = `fixed top-4 right-4 p-4 rounded-lg shadow-lg z-50 ${
        type === 'success' ? 'bg-green-500' :
        type === 'error' ? 'bg-red-500' :
        type === 'warning' ? 'bg-yellow-500' :
        'bg-blue-500'
    } text-white`;
    
    notification.textContent = message;
    document.body.appendChild(notification);
    
    setTimeout(() => {
        notification.remove();
    }, 3000);
}

// Validation des formulaires
function validateForm(formId) {
    const form = document.getElementById(formId);
    if (!form) return false;
    
    const requiredFields = form.querySelectorAll('[required]');
    let isValid = true;
    
    requiredFields.forEach(field => {
        if (!field.value.trim()) {
            field.classList.add('border-red-500');
            isValid = false;
        } else {
            field.classList.remove('border-red-500');
        }
    });
    
    return isValid;
}

// Prévisualisation d'images
function previewImage(input, previewId) {
    if (input.files && input.files[0]) {
        const reader = new FileReader();
        
        reader.onload = function(e) {
            const preview = document.getElementById(previewId);
            if (preview) {
                preview.src = e.target.result;
                preview.classList.remove('hidden');
            }
        };
        
        reader.readAsDataURL(input.files[0]);
    }
}
