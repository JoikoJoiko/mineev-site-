const themeToggle = document.querySelector('[data-theme-toggle]');
const root = document.documentElement;

const savedTheme = localStorage.getItem('theme');

if (savedTheme) {
    root.dataset.theme = savedTheme;
}

themeToggle?.addEventListener('click', () => {
    const nextTheme = root.dataset.theme === 'dark' ? 'light' : 'dark';

    root.dataset.theme = nextTheme;
    localStorage.setItem('theme', nextTheme);
});
