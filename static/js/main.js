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
    const choices = slider.querySelectorAll('.lineup button');

    const showSlide = (index) => {
        slides[currentIndex].querySelector('video')?.pause();
        slides[currentIndex].classList.remove('is-active');
        currentIndex = (index + slides.length) % slides.length;
        slides[currentIndex].classList.add('is-active');
        choices.forEach((choice, i) => choice.setAttribute('aria-pressed', i === currentIndex));
    };

    choices.forEach((choice, i) => choice.addEventListener('click', () => {
        if (i !== currentIndex) showSlide(i);
    }));

    prevButton?.addEventListener('click', () => {
        showSlide(currentIndex - 1);
    });

    nextButton?.addEventListener('click', () => {
        showSlide(currentIndex + 1);
    });
});

document.querySelectorAll('[data-collapsible]').forEach((list) => {
    const items = Array.from(list.querySelectorAll('[data-collapsible-item]'));
    const collapsedCount = Number(list.dataset.collapsedCount || 4);
    const toggle = list.parentElement?.querySelector('[data-collapsible-toggle]');

    if (!toggle || items.length <= collapsedCount) {
        return;
    }

    let isExpanded = false;

    const updateList = () => {
        items.forEach((item, index) => {
            item.hidden = !isExpanded && index >= collapsedCount;
        });

        toggle.textContent = isExpanded ? 'Свернуть' : 'Показать все';
    };

    toggle.addEventListener('click', () => {
        isExpanded = !isExpanded;
        updateList();
    });

    updateList();
});

const newsModal = document.querySelector('[data-news-modal]');
const newsContent = newsModal?.querySelector('[data-news-content]');

const closeNewsModal = () => {
    if (!newsModal || !newsContent) {
        return;
    }

    newsModal.hidden = true;
    newsContent.innerHTML = '';
};

document.querySelectorAll('[data-news-open]').forEach((card) => {
    const openNews = () => {
        const content = card.querySelector('.news-full-content');

        if (!newsModal || !newsContent || !content) {
            return;
        }

        newsContent.innerHTML = content.innerHTML;
        newsModal.hidden = false;
    };

    card.addEventListener('click', openNews);
    card.addEventListener('keydown', (event) => {
        if (event.key === 'Enter' || event.key === ' ') {
            event.preventDefault();
            openNews();
        }
    });
});

document.querySelectorAll('[data-news-close]').forEach((button) => {
    button.addEventListener('click', closeNewsModal);
});

newsModal?.addEventListener('click', (event) => {
    if (event.target === newsModal) {
        closeNewsModal();
    }
});

const pdfViewer = document.querySelector('[data-pdf-viewer]');
const pdfFrame = pdfViewer?.querySelector('[data-pdf-frame]');
const pdfTitle = pdfViewer?.querySelector('[data-pdf-title]');
const pdfNewTab = pdfViewer?.querySelector('[data-pdf-new-tab]');
const pdfDownload = pdfViewer?.querySelector('[data-pdf-download]');
const pdfCounter = pdfViewer?.querySelector('[data-pdf-counter]');
const pdfPrev = pdfViewer?.querySelector('[data-pdf-prev]');
const pdfNext = pdfViewer?.querySelector('[data-pdf-next]');
const pdfLinks = Array.from(document.querySelectorAll('[data-pdf-open]'));
let currentPdfIndex = 0;

const course = document.querySelector('.course');
if (course && pdfLinks.length) {
    const drawCourse = () => {
        const cols = Number(getComputedStyle(course).getPropertyValue('--cols'));
        const points = pdfLinks.map((link, index) => {
            const row = Math.floor(index / cols);
            const col = index % cols;
            link.style.gridArea = `${row + 1} / ${row % 2 ? cols - col : col + 1}`;
            return link;
        }).map(link => [link.offsetLeft + link.offsetWidth / 2, link.offsetTop + link.offsetHeight / 2]);
        let path = 'M' + points[0].join(' ');
        points.slice(1).forEach(([x, y], i) => {
            const prevY = points[i][1];
            if (prevY === y) {
                path += ` L${x} ${y}`;
            } else {
                const edge = x < course.clientWidth / 2 ? 10 : course.clientWidth - 10;
                path += ` C${edge} ${prevY} ${edge} ${y} ${x} ${y}`;
            }
        });
        course.querySelectorAll('path').forEach(lane => lane.setAttribute('d', path));
    };
    new ResizeObserver(drawCourse).observe(course);
}

const getPdfFrameSrc = (pdfSrc) => {
    const url = new URL(pdfSrc, window.location.href);
    url.searchParams.set('viewer_ts', Date.now().toString());
    return url.href;
};

const openPdfByIndex = (index) => {
    if (!pdfViewer || !pdfFrame || !pdfLinks.length) {
        return;
    }

    currentPdfIndex = (index + pdfLinks.length) % pdfLinks.length;
    const link = pdfLinks[currentPdfIndex];
    pdfLinks.forEach(item => item.classList.toggle('selected', item === link));
    const pdfSrc = link.dataset.pdfSrc || link.href;
    const title = link.dataset.pdfTitle || 'Нормы ВСК ГТО';

    pdfFrame.src = getPdfFrameSrc(pdfSrc);

    if (pdfTitle) {
        pdfTitle.textContent = title;
    }

    if (pdfNewTab) {
        pdfNewTab.href = pdfSrc;
    }

    if (pdfDownload) {
        pdfDownload.href = pdfSrc;
    }

    if (pdfCounter) {
        pdfCounter.textContent = `${currentPdfIndex + 1} / ${pdfLinks.length}`;
    }

    pdfViewer.hidden = false;
};

const closePdfViewer = () => {
    if (!pdfViewer) {
        return;
    }

    pdfViewer.hidden = true;

    if (pdfFrame) {
        pdfFrame.src = 'about:blank';
    }
};

pdfLinks.forEach((link, index) => {
    link.addEventListener('click', (event) => {
        if (!pdfViewer || !pdfFrame) {
            return;
        }

        event.preventDefault();
        openPdfByIndex(index);
    });
});

pdfPrev?.addEventListener('click', () => {
    openPdfByIndex(currentPdfIndex - 1);
});

pdfNext?.addEventListener('click', () => {
    openPdfByIndex(currentPdfIndex + 1);
});

document.querySelectorAll('[data-pdf-close]').forEach((button) => {
    button.addEventListener('click', closePdfViewer);
});

pdfViewer?.addEventListener('click', (event) => {
    if (event.target === pdfViewer) {
        closePdfViewer();
    }
});

document.addEventListener('keydown', (event) => {
    if (event.key === 'Escape' && newsModal && !newsModal.hidden) {
        closeNewsModal();
    }

    if (event.key === 'Escape' && pdfViewer && !pdfViewer.hidden) {
        closePdfViewer();
    }

    if (event.key === 'ArrowLeft' && pdfViewer && !pdfViewer.hidden) {
        openPdfByIndex(currentPdfIndex - 1);
    }

    if (event.key === 'ArrowRight' && pdfViewer && !pdfViewer.hidden) {
        openPdfByIndex(currentPdfIndex + 1);
    }
});
