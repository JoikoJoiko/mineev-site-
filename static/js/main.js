const scrollTopButton = document.querySelector('[data-scroll-top]');

scrollTopButton?.addEventListener('click', () => {
    window.scrollTo({
        top: 0,
        behavior: 'smooth',
    });
});

document.querySelectorAll('[data-slider]').forEach((slider) => {
    const slides = slider.querySelectorAll('.media-slide');
    const prevButton = slider.querySelector('[data-slider-prev]');
    const nextButton = slider.querySelector('[data-slider-next]');

    if (!slides.length) {
        return;
    }

    let currentIndex = 0;

    const showSlide = (index) => {
        slides[currentIndex].classList.remove('is-active');
        currentIndex = (index + slides.length) % slides.length;
        slides[currentIndex].classList.add('is-active');
    };

    prevButton?.addEventListener('click', () => {
        showSlide(currentIndex - 1);
    });

    nextButton?.addEventListener('click', () => {
        showSlide(currentIndex + 1);
    });
});
