(function () {
    const fileInput = document.getElementById('id_photo');
    const cropInput = document.getElementById('id_photo_crop_data');

    if (!fileInput || !cropInput) {
        return;
    }

    const existingPreview = document.querySelector('.admin-preview--hero');
    const cropper = document.createElement('div');
    cropper.className = 'hero-cropper';
    cropper.hidden = true;
    cropper.innerHTML = `
        <p class="hero-cropper__title">Обрежьте фото для главного экрана</p>
        <div class="hero-cropper__layout">
            <div class="hero-cropper__frame" data-crop-frame>
                <canvas class="hero-cropper__canvas" width="344" height="448"></canvas>
                <span class="hero-cropper__guide"></span>
            </div>
            <div class="hero-cropper__controls">
                <label class="hero-cropper__label">
                    Масштаб фото
                    <input class="hero-cropper__range" type="range" min="1" max="3" step="0.01" value="1" data-crop-zoom>
                </label>
                <p class="hero-cropper__text">Перетащите фото внутри рамки. Все, что видно в рамке, попадет в хиро-блок сайта.</p>
                <button class="hero-cropper__button" type="button" data-crop-center>Поставить по центру</button>
            </div>
        </div>
    `;

    fileInput.insertAdjacentElement('afterend', cropper);

    const frame = cropper.querySelector('[data-crop-frame]');
    const canvas = cropper.querySelector('canvas');
    const context = canvas.getContext('2d');
    const zoomInput = cropper.querySelector('[data-crop-zoom]');
    const centerButton = cropper.querySelector('[data-crop-center]');
    const outputWidth = 860;
    const outputHeight = 1120;

    let image = null;
    let baseScale = 1;
    let zoom = 1;
    let offsetX = 0;
    let offsetY = 0;
    let isDragging = false;
    let dragStartX = 0;
    let dragStartY = 0;
    let startOffsetX = 0;
    let startOffsetY = 0;
    let hasCropChanges = false;

    function clampOffsets() {
        if (!image) {
            return;
        }

        const scaledWidth = image.naturalWidth * baseScale * zoom;
        const scaledHeight = image.naturalHeight * baseScale * zoom;
        const minX = canvas.width - scaledWidth;
        const minY = canvas.height - scaledHeight;

        offsetX = Math.min(0, Math.max(minX, offsetX));
        offsetY = Math.min(0, Math.max(minY, offsetY));

        if (scaledWidth <= canvas.width) {
            offsetX = (canvas.width - scaledWidth) / 2;
        }

        if (scaledHeight <= canvas.height) {
            offsetY = (canvas.height - scaledHeight) / 2;
        }
    }

    function updateCropData() {
        if (!image || !hasCropChanges) {
            return;
        }

        const outputCanvas = document.createElement('canvas');
        outputCanvas.width = outputWidth;
        outputCanvas.height = outputHeight;
        const outputContext = outputCanvas.getContext('2d');
        const ratio = outputWidth / canvas.width;

        outputContext.fillStyle = '#ffffff';
        outputContext.fillRect(0, 0, outputWidth, outputHeight);
        outputContext.drawImage(
            image,
            offsetX * ratio,
            offsetY * ratio,
            image.naturalWidth * baseScale * zoom * ratio,
            image.naturalHeight * baseScale * zoom * ratio
        );

        cropInput.value = outputCanvas.toDataURL('image/jpeg', 0.92);
    }

    function draw() {
        if (!image) {
            return;
        }

        clampOffsets();
        context.clearRect(0, 0, canvas.width, canvas.height);
        context.drawImage(
            image,
            offsetX,
            offsetY,
            image.naturalWidth * baseScale * zoom,
            image.naturalHeight * baseScale * zoom
        );
        updateCropData();
    }

    function centerImage(markChanged) {
        if (!image) {
            return;
        }

        baseScale = Math.max(canvas.width / image.naturalWidth, canvas.height / image.naturalHeight);
        offsetX = (canvas.width - image.naturalWidth * baseScale * zoom) / 2;
        offsetY = (canvas.height - image.naturalHeight * baseScale * zoom) / 2;
        hasCropChanges = Boolean(markChanged);
        draw();
    }

    function loadImage(src, markChanged) {
        const nextImage = new Image();
        nextImage.onload = function () {
            image = nextImage;
            cropper.hidden = false;
            zoom = 1;
            zoomInput.value = '1';
            centerImage(markChanged);
        };
        nextImage.src = src;
    }

    fileInput.addEventListener('change', function () {
        const file = fileInput.files && fileInput.files[0];

        if (!file) {
            cropInput.value = '';
            return;
        }

        const reader = new FileReader();
        reader.onload = function (event) {
            loadImage(event.target.result, true);
        };
        reader.readAsDataURL(file);
    });

    zoomInput.addEventListener('input', function () {
        if (!image) {
            return;
        }

        const previousZoom = zoom;
        zoom = Number(zoomInput.value);
        const centerX = canvas.width / 2;
        const centerY = canvas.height / 2;

        offsetX = centerX - (centerX - offsetX) * (zoom / previousZoom);
        offsetY = centerY - (centerY - offsetY) * (zoom / previousZoom);
        hasCropChanges = true;
        draw();
    });

    centerButton.addEventListener('click', function () {
        centerImage(true);
    });

    frame.addEventListener('pointerdown', function (event) {
        if (!image) {
            return;
        }

        isDragging = true;
        dragStartX = event.clientX;
        dragStartY = event.clientY;
        startOffsetX = offsetX;
        startOffsetY = offsetY;
        frame.setPointerCapture(event.pointerId);
    });

    frame.addEventListener('pointermove', function (event) {
        if (!isDragging) {
            return;
        }

        offsetX = startOffsetX + event.clientX - dragStartX;
        offsetY = startOffsetY + event.clientY - dragStartY;
        hasCropChanges = true;
        draw();
    });

    frame.addEventListener('pointerup', function () {
        isDragging = false;
    });

    frame.addEventListener('pointercancel', function () {
        isDragging = false;
    });

    const form = fileInput.closest('form');
    if (form) {
        form.addEventListener('submit', updateCropData);
    }

    if (existingPreview && existingPreview.src) {
        loadImage(existingPreview.src, false);
    }
})();
