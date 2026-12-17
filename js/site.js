(() => {
  'use strict';

  const body = document.body;
  const configPath = body.dataset.siteConfig || 'site-config.json';
  const configUrl = new URL(configPath, document.baseURI);
  const isHttpsUrl = (value) => {
    if (typeof value !== 'string' || !value.trim()) return false;
    try {
      return new URL(value).protocol === 'https:';
    } catch {
      return false;
    }
  };

  const setExternalLink = (link, value) => {
    if (isHttpsUrl(value)) {
      link.href = value;
      link.hidden = false;
      link.target = '_blank';
      link.rel = 'noopener noreferrer';
    }
  };

  const applyContactSettings = (config) => {
    const repositoryLink = document.querySelector('[data-repository-link]');
    if (repositoryLink) {
      setExternalLink(repositoryLink, config.repositoryUrl);
      repositoryLink.closest('.repo-line').hidden = repositoryLink.hidden;
    }

    const profiles = document.querySelector('.profile-links');
    if (!profiles) return;
    const creator = config.creator || {};
    if (creator.name) {
      document.querySelectorAll('[data-creator-name]').forEach((node) => {
        node.textContent = creator.name;
      });
      document.querySelector('.creator').hidden = false;
      document.querySelector('.footer-credit').hidden = false;
      const focus = document.querySelector('.creator-focus');
      focus.textContent = creator.focus || '';
      focus.hidden = !creator.focus;
    }

    const links = profiles.querySelectorAll('[data-profile-link]');
    links.forEach((link) => {
      const profile = link.dataset.profileLink;
      const fallback = profile === 'github' && creator.name ? config.repositoryUrl : '';
      setExternalLink(link, creator[profile + 'Url'] || fallback);
    });
    const visible = profiles.querySelectorAll('[data-profile-link]:not([hidden])').length;
    profiles.hidden = visible === 0;
    profiles.querySelector('.profile-divider').hidden = visible < 2;
  };

  const resizeSameOriginFrame = (frame) => {
    try {
      const doc = frame.contentDocument;
      const content = doc && doc.querySelector('main');
      if (!doc || !content) return false;
      const measure = () => {
        const styles = doc.defaultView.getComputedStyle(content);
        const bottomMargin = Number.parseFloat(styles.marginBottom) || 0;
        // Avoid documentElement.scrollHeight: it includes the iframe viewport and
        // prevents the frame from shrinking after a disclosure closes.
        const height = Math.ceil(content.getBoundingClientRect().bottom + bottomMargin + 2);
        if (height > 0 && Math.abs(frame.getBoundingClientRect().height - height) > 1) {
          frame.style.height = `${height}px`;
        }
      };
      const scheduleMeasure = () => window.requestAnimationFrame(measure);
      measure();
      scheduleMeasure();
      window.setTimeout(measure, 80);
      if ('ResizeObserver' in window && !frame.dataset.resizeObserver) {
        const observer = new ResizeObserver(scheduleMeasure);
        observer.observe(content);
        frame.dataset.resizeObserver = 'true';
      }
      if (!frame.dataset.toggleListener) {
        doc.addEventListener('toggle', scheduleMeasure, true);
        frame.dataset.toggleListener = 'true';
      }
      return true;
    } catch {
      // Cross-origin pages cannot be measured; the responsive CSS height remains in effect.
      return false;
    }
  };

  const configureFeaturedPreview = (config) => {
    const image = document.querySelector('[data-featured-preview]');
    if (!image) return;
    const fallback = new URL(image.dataset.fallbackSrc || image.getAttribute('src'), document.baseURI);
    const story = ((config.visualizations || {}).coe || {});
    let source = fallback;
    if (isHttpsUrl(story.previewUrl)) {
      source = new URL(story.previewUrl);
    } else if (typeof story.previewUrl === 'string' && story.previewUrl.trim()) {
      try {
        const candidate = new URL(story.previewUrl, configUrl);
        if (candidate.origin === window.location.origin) source = candidate;
      } catch {
        // Keep the bundled preview when the optional URL is invalid.
      }
    }
    const isConfiguredSource = source.href !== fallback.href;
    if (isConfiguredSource) source.searchParams.set('_dl_refresh', String(Date.now()));
    if (image.src !== source.href) image.src = source.href;
    if (isConfiguredSource) {
      image.addEventListener('error', () => { image.src = fallback.href; }, { once: true });
    }
  };

  const configureVisualization = (config) => {
    const frame = document.querySelector('[data-story-embed]');
    if (!frame) return;
    const storyKey = frame.dataset.storyKey;
    const story = (config.visualizations || {})[storyKey];
    const status = document.querySelector('[data-embed-status]');
    const openLinks = document.querySelectorAll('[data-visualization-open], [data-visualization-open-inline]');
    const fallback = document.querySelector('[data-embed-fallback]');
    const showFallback = (message = 'If the embedded view is unavailable, use the direct-open link.') => {
      if (status) status.textContent = message;
      if (fallback) fallback.hidden = false;
    };

    if (!story) {
      showFallback('No visualization is configured for this story yet.');
      return;
    }

    let source;
    if (isHttpsUrl(story.externalUrl)) {
      source = new URL(story.externalUrl);
    } else if (typeof story.localUrl === 'string' && story.localUrl.trim()) {
      source = new URL(story.localUrl, configUrl);
    } else {
      if (status) status.textContent = 'No local or external HTML URL is configured for this story yet.';
      return;
    }

    openLinks.forEach((link) => {
      link.href = source.href;
      link.hidden = false;
    });
    frame.hidden = false;
    const frameContainer = frame.closest('.embed-frame');
    const isCrossOrigin = source.origin !== window.location.origin;
    if (frameContainer) frameContainer.classList.toggle('cross-origin-source', isCrossOrigin);
    const templateFrame = document.querySelector('[data-template-frame]');
    if (templateFrame) templateFrame.classList.add('has-visualization');
    if (status) {
      status.textContent = isCrossOrigin
        ? 'Using the configured external HTML source; its display height may be approximate.'
        : 'Using the locally hosted original HTML source.';
    }

    // A unique query parameter encourages hosts and browsers to request the latest
    // HTML when a refresh job replaces the file at the same stable URL.
    source.searchParams.set('_dl_refresh', String(Date.now()));
    frame.addEventListener('load', () => {
      const sameOrigin = resizeSameOriginFrame(frame);
      if (status) {
        status.textContent = sameOrigin
          ? 'Interactive visualization ready. Its original source notes remain inside the visualization.'
          : 'External visualization loaded. If its content is cut off, use the direct-open link.';
      }
    }, { once: true });
    frame.addEventListener('error', () => showFallback('The visualization could not be embedded. Use the direct-open link.'), { once: true });
    frame.src = source.href;
  };

  fetch(configUrl.href, { cache: 'no-store' })
    .then((response) => {
      if (!response.ok) throw new Error(`Configuration request returned ${response.status}`);
      return response.json();
    })
    .then((config) => {
      applyContactSettings(config);
      configureFeaturedPreview(config);
      configureVisualization(config);
    })
    .catch(() => {
      const status = document.querySelector('[data-embed-status]');
      const fallback = document.querySelector('[data-embed-fallback]');
      if (status) status.textContent = 'Site configuration could not be loaded. Use the direct-open link if available.';
      if (fallback) fallback.hidden = false;
    });
})();
