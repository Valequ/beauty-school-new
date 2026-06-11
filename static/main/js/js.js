class FAQAccordion {
    constructor(selector = '.faq-accordion') {
        this.accordion = document.querySelector(selector);
        if (!this.accordion) return;
        
        this.init();
    }
    
    init() {
        this.accordion.querySelectorAll('.faq-question').forEach(question => {
            question.addEventListener('click', (e) => this.toggleItem(e.currentTarget));
            question.addEventListener('keydown', (e) => {
                if (e.key === 'Enter' || e.key === ' ') {
                    e.preventDefault();
                    this.toggleItem(e.currentTarget);
                }
            });
            
            question.setAttribute('role', 'button');
            question.setAttribute('tabindex', '0');
            question.setAttribute('aria-expanded', 'false');
            question.setAttribute('aria-controls', this.getAnswerId(question));
        });
        
    }
    
    toggleItem(question) {
        const item = question.closest('.faq-item');
        const isActive = item.classList.contains('active');
        const answer = item.querySelector('.faq-answer');
        const icon = question.querySelector('.faq-icon');
        
        if (isActive) {
            this.closeItem(item, answer, icon);
        } else {
            this.openItem(item, answer, icon);
            
        }
    }
    
    openItem(item, answer, icon) {
        item.classList.add('active');
        answer.style.maxHeight = answer.scrollHeight + 'px';
        icon.style.transform = 'rotate(45deg)';
        
        item.querySelector('.faq-question').setAttribute('aria-expanded', 'true');
    }
    
    closeItem(item, answer, icon) {
        item.classList.remove('active');
        answer.style.maxHeight = '0';
        icon.style.transform = 'rotate(0deg)';
        
        item.querySelector('.faq-question').setAttribute('aria-expanded', 'false');
    }
    
    closeOthers(currentItem) {
        this.accordion.querySelectorAll('.faq-item.active').forEach(item => {
            if (item !== currentItem) {
                const answer = item.querySelector('.faq-answer');
                const icon = item.querySelector('.faq-icon');
                this.closeItem(item, answer, icon);
            }
        });
    }
    
    openFirstItem() {
        const firstItem = this.accordion.querySelector('.faq-item');
        if (firstItem) {
            const question = firstItem.querySelector('.faq-question');
            this.toggleItem(question);
        }
    }
    
    getAnswerId(question) {
        const item = question.closest('.faq-item');
        return 'faq-answer-' + Array.from(this.accordion.querySelectorAll('.faq-item')).indexOf(item);
    }
}

document.addEventListener('DOMContentLoaded', function() {
    new FAQAccordion();
});

document.addEventListener('DOMContentLoaded', function() {
    const isAuthenticated = document.body.classList.contains('user-authenticated');
    const loginUrl = document.querySelector('meta[name="login-url"]')?.content || '/users/login/';
    
    const modal = document.getElementById('orderModal');
    const closeButton = document.getElementById('closeModal');
    const formatOptions = document.querySelectorAll('.format-option');
    const calendarSection = document.getElementById('calendarSection');
    const infoMessage = document.getElementById('infoMessage');
    const paymentOptions = document.querySelectorAll('.payment-option');
    const agreementCheckbox = document.querySelector('.agreement-checkbox');
    const submitOrderBtn = document.querySelector('.submit-order-btn');
    
    let pendingOrderData = null;
    
    const buyButtons = document.querySelectorAll('.buy-button, .btn.btn--gold');
    
    function openModal() {
        modal.style.display = 'flex';
        document.body.style.overflow = 'hidden';
    }
    
    function closeModal() {
        if (modal) {
            modal.style.display = 'none';
            document.body.style.overflow = 'auto';
        }
    }
    
    function fillModalData(courseTitle, tariffName, price, courseId, tariffId) {
        const modalTariffName = document.getElementById('modal-tariff-name');
        const coursePrice = document.querySelector('.course-price');
        const submitText = document.querySelector('.submit-text');
        const selectedTariffId = document.getElementById('selectedTariffId');
        const formatValue = document.getElementById('formatValue');
        const modalCourseLevel = document.getElementById('modalCourseLevel');
        
        if (modalTariffName) modalTariffName.textContent = tariffName || '';
        if (coursePrice) coursePrice.textContent = (price || '0') + ' ₽';
        if (submitText) submitText.textContent = `Оформить заказ за ${price || '0'} ₽`;
        
        if (selectedTariffId) selectedTariffId.value = tariffId || '';
        
        modal.dataset.courseId = courseId;
        modal.dataset.tariffName = tariffName;
        modal.dataset.price = price;
    }
    
    function checkForPendingOrder() {
        const urlParams = new URLSearchParams(window.location.search);
        const pendingCourse = urlParams.get('pending_course');
        const pendingTariff = urlParams.get('pending_tariff');
        const pendingPrice = urlParams.get('pending_price');
        const pendingId = urlParams.get('pending_id');
        const agreementCheckbox = document.querySelector('.agreement-checkbox');
        
        if (pendingCourse && pendingTariff && isAuthenticated) {
            fillModalData(pendingCourse, pendingTariff, pendingPrice, pendingId);
            openModal();
            
            setTimeout(() => {
                const newUrl = window.location.pathname;
                window.history.replaceState({}, document.title, newUrl);
            }, 1000);
        }
    }
    
    checkForPendingOrder();
    
    buyButtons.forEach(button => {
        button.addEventListener('click', function(e) {
            e.preventDefault();
            e.stopPropagation();
            
            const courseTitle = this.dataset.courseTitle;
            const tariffName = this.dataset.tariffName;
            const price = this.dataset.price;
            const courseId = this.dataset.courseId;
            const tariffId = this.dataset.tariffId; 
            
            if (!isAuthenticated) {
                pendingOrderData = {
                    title: courseTitle,
                    tariff: tariffName,
                    price: price,
                    id: courseId
                };
                
                const returnUrl = `${window.location.pathname}?pending_course=${encodeURIComponent(courseTitle)}&pending_tariff=${encodeURIComponent(tariffName)}&pending_price=${price}&pending_id=${courseId}`;
                
                window.location.href = loginUrl + '?next=' + encodeURIComponent(returnUrl) + '&show_login_message=1';
                return;
            }
            
            if (modal) {
                fillModalData(courseTitle, tariffName, price, courseId, tariffId);
                openModal();
            }
        });
    });
    
    if (closeButton && modal) {
        closeButton.addEventListener('click', closeModal);
    }
    
    if (modal) {
        modal.addEventListener('click', function(event) {
            if (event.target === modal) {
                closeModal();
            }
        });
        
        const modalContainer = modal.querySelector('.modal-container');
        if (modalContainer) {
            modalContainer.addEventListener('click', function(e) {
                e.stopPropagation();
            });
        }
    }

    if (formatOptions.length > 0) {
        formatOptions.forEach(option => {
            option.addEventListener('click', function() {
                formatOptions.forEach(opt => {
                    opt.classList.remove('format-selected');
                });
                
                this.classList.add('format-selected');
                
                const formatValue = document.getElementById('formatValue');
                const format = this.getAttribute('data-format');
                
                if (formatValue) {
                    formatValue.textContent = format === 'online' ? 'Онлайн' : 'Офлайн';
                }
                
                if (calendarSection) {
                    if (format === 'offline') {
                        calendarSection.style.display = 'flex';
                        if (infoMessage) {
                            infoMessage.innerHTML = '<span class="info-icon"></span><span class="info-text">Администратор свяжется с вами для назначения даты занятия, также вы сами можете записаться в свободную дату</span>';
                        }
                    } else {
                        calendarSection.style.display = 'none';
                        // Для онлайн — НИЧЕГО НЕ МЕНЯЕМ, оставляем HTML с email
                    }
                }
            });
        });
    }
    
    if (paymentOptions.length > 0) {
        paymentOptions.forEach(option => {
            option.addEventListener('click', function() {
                paymentOptions.forEach(opt => {
                    opt.classList.remove('payment-selected');
                });
                
                this.classList.add('payment-selected');
            });
        });
    }
    
    if (agreementCheckbox) {
        agreementCheckbox.addEventListener('click', function() {
            this.classList.toggle('checked');
        });
    }
    
    if (submitOrderBtn) {
        submitOrderBtn.addEventListener('click', async function(e) {
            e.preventDefault();
            

            
            const tariffId = document.getElementById('selectedTariffId')?.value;
            const courseId = modal.dataset.courseId;
            
            
            if (!courseId || !tariffId) {
                alert('Ошибка: не выбран курс или тариф');
                return;
            }
            
            try {
                submitOrderBtn.disabled = true;
                submitOrderBtn.innerHTML = 'Оформляем...';
                
                const response = await fetch('/catalog/create-order/', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                        'X-CSRFToken': getCookie('csrftoken')
                    },
                    body: JSON.stringify({
                        course_id: courseId,
                        tariff_id: tariffId,
                        format: document.querySelector('.format-option.format-selected')?.dataset.format || 'online',
                        payment_method: document.querySelector('.payment-option.payment-selected .payment-name')?.textContent || 'Банковская карта',
                        offer_accept: document.querySelector('input[name="offer_accept"]').checked
                    })
                });
                
                const result = await response.json();
                
                if (result.status === 'success') {
                    closeModal();
                    window.location.href = result.redirect_url;
                } else {
                    alert('❌ Ошибка: ' + result.message);
                    submitOrderBtn.disabled = false;
                    submitOrderBtn.innerHTML = '<img src="/static/main/img/icon/basket.png" alt=""><span class="submit-text">Оформить заказ</span>';
                }
            } catch (error) {
                console.error('Ошибка:', error);
                alert('Произошла ошибка при оформлении заказа');
                submitOrderBtn.disabled = false;
                submitOrderBtn.innerHTML = '<img src="/static/main/img/icon/basket.png" alt=""><span class="submit-text">Оформить заказ</span>';
            }
        });
    }

    function getCookie(name) {
        let cookieValue = null;
        if (document.cookie && document.cookie !== '') {
            const cookies = document.cookie.split(';');
            for (let i = 0; i < cookies.length; i++) {
                const cookie = cookies[i].trim();
                if (cookie.substring(0, name.length + 1) === (name + '=')) {
                    cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                    break;
                }
            }
        }
        return cookieValue;
    }
    
    
    document.addEventListener('keydown', function(e) {
        if (e.key === 'Escape' && modal && modal.style.display === 'flex') {
            closeModal();
        }
    });
});

document.addEventListener('DOMContentLoaded', function() {
    const navItems = document.querySelectorAll('.nav-item');
    const sections = document.querySelectorAll('.section');
    const courseTabs = document.querySelectorAll('.course-tab');
    const courseTabsFull = document.querySelectorAll('.course-tab-full');
    
    function switchSection(sectionId) {
        sections.forEach(section => {
            section.classList.remove('active');
        });
        
        const activeSection = document.getElementById(`${sectionId}-section`);
        if (activeSection) {
            activeSection.classList.add('active');
        }
        
        navItems.forEach(item => {
            item.classList.remove('active');
            if (item.dataset.section === sectionId) {
                item.classList.add('active');
            }
        });
        
        window.scrollTo({
            top: 0,
            behavior: 'smooth'
        });
        
        localStorage.setItem('activeSection', sectionId);
    }
    
    function switchCourseTab(tabId) {
        courseTabs.forEach(tab => {
            tab.classList.remove('active');
            if (tab.dataset.tab === tabId) {
                tab.classList.add('active');
            }
        });
        
        const activeCourses = document.getElementById(`${tabId}-courses`);
        const allCourseGrids = document.querySelectorAll('.courses-grid1');
        
        allCourseGrids.forEach(grid => {
            grid.classList.remove('active-tab');
            grid.style.display = 'none';
        });
        
        if (activeCourses) {
            activeCourses.classList.add('active-tab');
            activeCourses.style.display = 'flex';
        }
        
        localStorage.setItem('activeCourseTab', tabId);
    }
    
    function switchCourseTabFull(tabId) {
        courseTabsFull.forEach(tab => {
            tab.classList.remove('active');
            if (tab.dataset.tab === tabId) {
                tab.classList.add('active');
            }
        });
        
    }
    
    navItems.forEach(item => {
        item.addEventListener('click', function() {
            const sectionId = this.dataset.section;
            switchSection(sectionId);
        });
    });
    
    courseTabs.forEach(tab => {
        tab.addEventListener('click', function() {
            const tabId = this.dataset.tab;
            switchCourseTab(tabId);
        });
    });
    
    courseTabsFull.forEach(tab => {
        tab.addEventListener('click', function() {
            const tabId = this.dataset.tab;
            switchCourseTabFull(tabId);
        });
    });
    

    
    // const savedSection = localStorage.getItem('activeSection') || 'dashboard';
    // const savedCourseTab = localStorage.getItem('activeCourseTab') || 'active';
    switchSection('dashboard');
    switchSection(savedSection);
    switchCourseTab(savedCourseTab);
    
                
});

document.addEventListener('DOMContentLoaded', function() {
    const messages = document.querySelectorAll('.gold-message');
    
    messages.forEach(function(message) {
        setTimeout(function() {
            if (message.parentNode) {
                message.style.opacity = '0';
                message.style.transform = 'translateX(30px)';
                message.style.transition = 'all 0.3s ease';
                
                setTimeout(function() {
                    if (message.parentNode) {
                        message.remove();
                        cleanupContainer();
                    }
                }, 300);
            }
        }, 4000);
    });
    
    function cleanupContainer() {
        const container = document.querySelector('.gold-messages-container');
        if (container && container.children.length === 0) {
            container.remove();
        }
    }
});

document.addEventListener('DOMContentLoaded', function() {
    const blockButtons = document.querySelectorAll('.block2');
    const blockContents = document.querySelectorAll('.programm-read');
    
    function switchBlock(blockNumber) {
        blockButtons.forEach(btn => {
            btn.classList.remove('active');
        });
        
        blockContents.forEach(content => {
            content.classList.remove('active');
            content.style.display = 'none';
        });
        
        const activeButton = document.querySelector(`.block2[data-block="${blockNumber}"]`);
        if (activeButton) {
            activeButton.classList.add('active');
        }
        
        const activeContent = document.getElementById(`block-${blockNumber}`);
        if (activeContent) {
            activeContent.classList.add('active');
            activeContent.style.display = 'flex';
        }
    }
    
    blockButtons.forEach(button => {
        button.addEventListener('click', function() {
            const blockId = this.getAttribute('data-block');
            switchBlock(blockId);
        });
    });
    
    switchBlock('1');
});

document.addEventListener('DOMContentLoaded', function() {
    const avatarInput = document.getElementById('id_avatar');
    const avatarPreview = document.getElementById('avatarPreview');
    const deleteAvatarBtn = document.getElementById('deleteAvatarBtn');
    const deleteOption = document.getElementById('deleteOption');
    const deleteAvatarCheckbox = document.getElementById('deleteAvatarCheckbox');
    const defaultAvatarUrl = '/static/main/img/icon/default-avatar.png';
    

    
    if (avatarInput) {
        avatarInput.addEventListener('change', function(e) {
            const file = e.target.files[0];
            if (file) {
                if (file.size > 2 * 1024 * 1024) {
                    alert('Файл слишком большой. Максимальный размер 2 МБ');
                    this.value = '';
                    return;
                }
                
                if (!file.type.match('image.*')) {
                    alert('Пожалуйста, выберите изображение');
                    this.value = '';
                    return;
                }
                
                const reader = new FileReader();
                reader.onload = function(e) {
                    avatarPreview.src = e.target.result;
                };
                reader.readAsDataURL(file);
                
                if (deleteAvatarCheckbox) {
                    deleteAvatarCheckbox.checked = false;
                    if (deleteOption) {
                        deleteOption.style.display = 'none';
                    }
                }
            }
        });
    }
    
    if (deleteAvatarBtn) {
        deleteAvatarBtn.addEventListener('click', function() {
            if (confirm('Вы уверены, что хотите удалить фото профиля?')) {
                if (deleteOption) {
                    deleteOption.style.display = 'block';
                }
                
                if (deleteAvatarCheckbox) {
                    deleteAvatarCheckbox.checked = true;
                }
                
                avatarPreview.src = defaultAvatarUrl;
                
                if (avatarInput) {
                    avatarInput.value = '';
                }
                
                this.disabled = true;
                this.classList.add('disabled');
                this.textContent = '✓ Фото отмечено для удаления';
            }
        });
    }
    
    if (deleteAvatarCheckbox) {
        deleteAvatarCheckbox.addEventListener('change', function() {
            if (!this.checked && deleteAvatarBtn) {
                deleteAvatarBtn.disabled = false;
                deleteAvatarBtn.classList.remove('disabled');
                deleteAvatarBtn.innerHTML = '<span class="delete-icon">🗑️</span> Удалить фото';
            }
        });
    }
});

document.addEventListener('DOMContentLoaded', function() {
    const filterForm = document.getElementById('filterForm');
    if (!filterForm) return;
    
    let scrollPosition = 0;
    
    function applyFilters() {
        scrollPosition = window.pageYOffset || document.documentElement.scrollTop;
        
        const formData = new FormData(filterForm);
        const params = new URLSearchParams(formData).toString();
        
        const url = window.location.pathname + '?' + params + '#catalog-start';
        
        history.pushState({}, '', url);
        
        const coursesGrid = document.querySelector('.courses-grid');
        if (coursesGrid) {
            coursesGrid.style.opacity = '0.5';
            coursesGrid.style.transition = 'opacity 0.3s';
        }
        
        fetch(window.location.pathname + '?' + params, {
            headers: {
                'X-Requested-With': 'XMLHttpRequest'
            }
        })
        .then(response => response.text())
        .then(html => {
            const temp = document.createElement('div');
            temp.innerHTML = html;
            
            const newCoursesGrid = temp.querySelector('.courses-grid');
            const currentCoursesGrid = document.querySelector('.courses-grid');
            
            if (newCoursesGrid && currentCoursesGrid) {
                currentCoursesGrid.innerHTML = newCoursesGrid.innerHTML;
            }
            
            const newResults = temp.querySelector('.filter-results');
            const currentResults = document.querySelector('.filter-results');
            if (newResults && currentResults) {
                currentResults.innerHTML = newResults.innerHTML;
            }
            
            const newCategories = temp.querySelectorAll('.category-text');
            const currentCategories = document.querySelectorAll('.category-text');
            
            currentCategories.forEach((cat, index) => {
                cat.classList.remove('active');
                
                if (newCategories[index] && newCategories[index].classList.contains('active')) {
                    cat.classList.add('active');
                }
            });
            
            const newCheckboxes = temp.querySelectorAll('.checkbox-input');
            const currentCheckboxes = document.querySelectorAll('.checkbox-input');
            
            currentCheckboxes.forEach((cb, index) => {
                if (newCheckboxes[index]) {
                    cb.checked = newCheckboxes[index].checked;
                }
            });
            
            if (coursesGrid) {
                coursesGrid.style.opacity = '1';
            }
            
            setTimeout(() => {
                const catalogStart = document.getElementById('catalog-start');
                if (catalogStart) {
                    window.scrollTo({
                        top: scrollPosition,
                        behavior: 'smooth'
                    });
                }
            }, 100);
        })
        .catch(error => {
            console.error('Ошибка фильтрации:', error);
            if (coursesGrid) {
                coursesGrid.style.opacity = '1';
            }
        });
    }
    
    let debounceTimer;
    function debounce(func, delay) {
        clearTimeout(debounceTimer);
        debounceTimer = setTimeout(func, delay);
    }
    
    const checkboxes = document.querySelectorAll('.checkbox-input');
    checkboxes.forEach(checkbox => {
        checkbox.addEventListener('change', function() {
            applyFilters();
        });
    });
    
    const searchInput = document.querySelector('.filter-search');
    if (searchInput) {
        searchInput.addEventListener('input', function() {
            debounce(() => applyFilters(), 500);
        });
        
        searchInput.addEventListener('keypress', function(e) {
            if (e.key === 'Enter') {
                e.preventDefault();
                applyFilters();
            }
        });
    }
    
    const categoryLinks = document.querySelectorAll('.category-text');
    categoryLinks.forEach(link => {
        link.addEventListener('click', function(e) {
            e.preventDefault();
            
            const url = new URL(this.href, window.location.origin);
            
            const category = url.searchParams.get('category');
            
            const formData = new FormData(filterForm);
            
            if (category) {
                const categoryInput = document.createElement('input');
                categoryInput.type = 'hidden';
                categoryInput.name = 'category';
                categoryInput.value = category;
                
                const oldCategory = filterForm.querySelector('input[name="category"]');
                if (oldCategory) oldCategory.remove();
                
                filterForm.appendChild(categoryInput);
            } else {
                const oldCategory = filterForm.querySelector('input[name="category"]');
                if (oldCategory) oldCategory.remove();
            }
            
            url.searchParams.forEach((value, key) => {
                if (key === 'format' || key === 'level') {
                    const checkbox = document.querySelector(`.checkbox-input[name="${key}"][value="${value}"]`);
                    if (checkbox) checkbox.checked = true;
                }
            });
            
            if (searchInput && url.searchParams.has('search')) {
                searchInput.value = url.searchParams.get('search');
            }
            
            applyFilters();
        });
    });
    
    const resetButton = document.querySelector('a[href="?"]');
    if (resetButton) {
        resetButton.addEventListener('click', function(e) {
            e.preventDefault();
            
            document.querySelectorAll('.checkbox-input').forEach(cb => cb.checked = false);
            
            if (searchInput) {
                searchInput.value = '';
            }
            
            const oldCategory = filterForm.querySelector('input[name="category"]');
            if (oldCategory) oldCategory.remove();
            
            applyFilters();
        });
    }
    
    filterForm.addEventListener('submit', function(e) {
        e.preventDefault();
        applyFilters();
    });
    
    if (window.location.hash === '#catalog-start') {
        setTimeout(() => {
            const catalogStart = document.getElementById('catalog-start');
            if (catalogStart) {
                catalogStart.scrollIntoView({ behavior: 'smooth' });
            }
        }, 100);
    }
});

document.addEventListener('DOMContentLoaded', function() {
    const navLinks = document.querySelectorAll('.nav a');
    const path = window.location.pathname;
    const headerHeight = 52;
    const isHomePage = path === '/' || path === '/index/';
    
    const removeActive = () => navLinks.forEach(l => l.classList.remove('active'));
    
    function scrollWithOffset(element) {
        if (element) {
            const offset = headerHeight + 20;
            const elementPosition = element.getBoundingClientRect().top;
            const offsetPosition = elementPosition + window.pageYOffset - offset;
            
            window.scrollTo({
                top: offsetPosition,
                behavior: 'smooth'
            });
        }
    }
    
    if (isHomePage && window.location.hash) {
        const hash = window.location.hash.substring(1);
        const activeLink = document.querySelector(`.nav a[href="#${hash}"]`);
        if (activeLink) {
            removeActive();
            activeLink.classList.add('active');
        }
    }
    
    navLinks.forEach(link => {
        link.addEventListener('click', function(e) {
            const href = this.getAttribute('href');
            
            removeActive();
            
            this.classList.add('active');
            
            if (href.includes('#') && isHomePage) {
                e.preventDefault();
                
                const hash = href.split('#')[1];
                const element = document.getElementById(hash);
                
                if (element) {
                    scrollWithOffset(element);
                    
                    history.pushState(null, null, '#' + hash);
                }
            }
        });
    });
    
});

document.addEventListener('DOMContentLoaded', function() {
    const button = document.querySelector('.btn.btn--gold.scroll-to[data-target="obucheniya"]');
    if (button) {
        button.addEventListener('click', function(e) {
            e.preventDefault();
            const target = document.getElementById('obucheniya');
            if (target) {
                const headerHeight = 52;
                const offset = headerHeight + 20;
                const targetPosition = target.getBoundingClientRect().top + window.pageYOffset - offset;
                
                window.scrollTo({
                    top: targetPosition,
                    behavior: 'smooth'
                });
            }
        });
    }
});

document.addEventListener('DOMContentLoaded', function() {
    const courseTabsFull = document.querySelectorAll('.course-tab-full');
    const courseContainers = {
        'all': document.getElementById('all-courses'),
        'active': document.getElementById('active-courses-full'),
        'completed': document.getElementById('completed-courses-full')
    };
    
    function switchCoursesTab(tabId) {
        courseTabsFull.forEach(tab => {
            tab.classList.remove('active');
            if (tab.dataset.tab === tabId) {
                tab.classList.add('active');
            }
        });
        
        Object.values(courseContainers).forEach(container => {
            if (container) {
                container.classList.remove('active-tab');
                container.style.display = 'none';
            }
        });
        
        if (courseContainers[tabId]) {
            courseContainers[tabId].classList.add('active-tab');
            courseContainers[tabId].style.display = 'flex';
        }
    }
    
    courseTabsFull.forEach(tab => {
        tab.addEventListener('click', function() {
            const tabId = this.dataset.tab;
            switchCoursesTab(tabId);
        });
    });
    
    switchCoursesTab('all');
});


document.addEventListener('DOMContentLoaded', function() {
    const reviewsContainer = document.querySelector('.reviews_content');
    const prevBtn = document.querySelector('.arrows .arrows_rl:first-child');
    const nextBtn = document.querySelector('.arrows .arrows_rl:last-child');
    
    if (!reviewsContainer || !prevBtn || !nextBtn) return;
    
    const reviewItems = document.querySelectorAll('.reviews1');
    if (reviewItems.length <= 3) return;
    
    let currentIndex = 0;
    const visibleCount = 3;
    
    function showReviews() {
        reviewItems.forEach((item, index) => {
            if (index >= currentIndex && index < currentIndex + visibleCount) {
                item.style.display = 'flex';
            } else {
                item.style.display = 'none';
            }
        });
    }
    
    showReviews();
    
    prevBtn.addEventListener('click', function() {
        if (currentIndex > 0) {
            currentIndex--;
            showReviews();
        }
    });
    
    nextBtn.addEventListener('click', function() {
        if (currentIndex + visibleCount < reviewItems.length) {
            currentIndex++;
            showReviews();
        }
    });
});
