const scrollTopButton = document.querySelector('[data-scroll-top]');

scrollTopButton?.addEventListener('click', () => {
    window.scrollTo({
        top: 0,
        behavior: 'smooth',
    });
});
