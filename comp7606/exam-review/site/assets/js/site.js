/* ============================================================
   DASC7606C 期末复习站 — 共享脚本
   功能：顶栏/侧边目录自动生成、滚动高亮、阅读进度、代码复制、
        图片放大、上下章导航、KaTeX/highlight.js 初始化
   ============================================================ */
(function () {
  'use strict';

  /* ---------- 章节清单（顺序即上一章/下一章顺序） ---------- */
  var CHAPTERS = [
    { id: 'python', file: 'python-basics.html', no: 'Py', title: 'Python / NumPy 速成与代码导读', short: 'Python 速成' },
    { id: 'ch01', file: 'ch01.html', no: '01', title: '深度学习导论、机器学习基础与模仿学习', short: '深度学习导论' },
    { id: 'ch02', file: 'ch02.html', no: '02', title: '神经网络与反向传播', short: '神经网络与反向传播' },
    { id: 'ch03', file: 'ch03.html', no: '03', title: 'CNN、Transformer 与计算机视觉', short: 'CNN、Transformer 与视觉' },
    { id: 'ch04', file: 'ch04.html', no: '04', title: '大语言模型与基础模型', short: '大语言模型与基础模型' },
    { id: 'ch05', file: 'ch05.html', no: '05', title: '人形机器人与全身智能', short: '人形机器人与全身智能' },
    { id: 'ch06', file: 'ch06.html', no: '06', title: '负责任的人工智能', short: '负责任的人工智能' },
    { id: 'ch07', file: 'ch07.html', no: '07', title: '具身系统中的世界模型', short: '具身世界模型' },
    { id: 'ch08', file: 'ch08.html', no: '08', title: '课程总结与考点串讲', short: '课程总结与考点串讲' },
    { id: 'examples', file: 'calc-examples.html', no: 'Σ', title: '计算题算例专项：公式 → 数字 → 步骤', short: '计算题算例专项' },
    { id: 'appx', file: 'appendix-gpu.html', no: 'A', title: '附录：GPU 并行计算、MUSA 与 AI 算力', short: '附录：GPU 与 AI 算力' },
    { id: 'cheatsheet', file: 'cheatsheet.html', no: '★', title: '考前速查：公式、要点与易错清单', short: '考前速查' }
  ];

  var $ = function (sel, ctx) { return (ctx || document).querySelector(sel); };
  var $$ = function (sel, ctx) { return Array.prototype.slice.call((ctx || document).querySelectorAll(sel)); };

  function el(tag, cls, html) {
    var e = document.createElement(tag);
    if (cls) e.className = cls;
    if (html != null) e.innerHTML = html;
    return e;
  }

  function currentChapterId() {
    return document.body.getAttribute('data-chapter') || '';
  }

  function chapterIndex(id) {
    for (var i = 0; i < CHAPTERS.length; i++) if (CHAPTERS[i].id === id) return i;
    return -1;
  }

  /* ---------- 顶栏 ---------- */
  function buildTopnav() {
    var cid = currentChapterId();
    var nav = el('header');
    nav.id = 'topnav';
    var inner = el('div', 'topnav-inner');
    var cur = CHAPTERS[chapterIndex(cid)];
    inner.appendChild(el('a', 'brand',
      '<span class="course">DASC7606C</span><span class="sep">/</span>' +
      '<span class="site">深度学习 · 期末复习</span>'));
    var links = el('div', 'topnav-links');
    links.appendChild(a_('index.html', '首页', cid === ''));
    CHAPTERS.forEach(function (c) {
      var link = a_(c.file, c.no, c.id === cid);
      link.title = c.no + ' · ' + c.title;
      link.setAttribute('aria-label', c.no + ' · ' + c.title);
      links.appendChild(link);
    });
    inner.appendChild(links);
    inner.appendChild(el('div', 'topnav-spacer'));
    var toggle = el('button', '', '☰ 目录');
    toggle.id = 'toc-toggle';
    toggle.type = 'button';
    inner.appendChild(toggle);
    nav.appendChild(inner);
    // separate progress element below nav (not sticky itself)
    var bar = el('div');
    bar.id = 'read-progress';
    nav.appendChild(bar);
    document.body.insertBefore(nav, document.body.firstChild);
    toggle.addEventListener('click', function () { document.body.classList.toggle('toc-open'); });
    var bd = el('div');
    bd.id = 'sidebar-backdrop';
    bd.addEventListener('click', function () { document.body.classList.remove('toc-open'); });
    document.body.insertBefore(bd, document.body.firstChild);
  }

  function a_(href, text, active) {
    var a = document.createElement('a');
    a.href = href;
    a.textContent = text;
    if (active) a.className = 'active';
    return a;
  }

  /* ---------- 标题锚点与目录 ---------- */
  function headingId(h, counters) {
    if (h.id) return h.id;
    var level = parseInt(h.tagName.substring(1), 10);
    var id;
    if (level === 2) {
      counters.h2 += 1; counters.h3 = 0;
      id = 'sec-' + counters.h2;
    } else if (level === 3) {
      counters.h3 += 1;
      id = 'sec-' + counters.h2 + '-' + counters.h3;
    } else {
      id = 'sec-h4-' + (++counters.h4);
    }
    h.id = id;
    return id;
  }

  function decorateHeadings() {
    var counters = { h2: 0, h3: 0, h4: 0 };
    $$('main.content h2, main.content h3').forEach(function (h) {
      headingId(h, counters);
      if (!h.querySelector('.anchor')) {
        var a = document.createElement('a');
        a.className = 'anchor';
        a.href = '#' + h.id;
        a.textContent = '#';
        a.setAttribute('aria-label', '链接到本节');
        h.appendChild(a);
      }
    });
  }

  function buildSidebar() {
    var main = $('main.content');
    if (!main) return;
    var cid = currentChapterId();
    var cur = CHAPTERS[chapterIndex(cid)];
    var aside = document.createElement('aside');
    aside.id = 'sidebar';
    var title = el('div', 'toc-title');
    title.appendChild(el('span', '', '本章目录'));
    title.appendChild(a_('index.html', '全部章节'));
    aside.appendChild(title);
    var ul = document.createElement('ul');
    ul.id = 'toc';
    var curLi = null;
    $$('main.content h2, main.content h3').forEach(function (h) {
      var level = parseInt(h.tagName.substring(1), 10);
      var a = document.createElement('a');
      a.href = '#' + h.id;
      a.textContent = h.textContent.replace(/#\s*$/, '').trim();
      var li = document.createElement('li');
      li.appendChild(a);
      if (level === 2) {
        ul.appendChild(li);
        curLi = el('ul');
        li.appendChild(curLi);
      } else if (curLi) {
        curLi.appendChild(li);
      } else {
        ul.appendChild(li);
      }
    });
    aside.appendChild(ul);
    var foot = el('div', 'toc-foot');
    foot.appendChild(a_('index.html', '← 返回首页'));
    var ci = chapterIndex(cid);
    if (ci > 0) {
      var p = CHAPTERS[ci - 1];
      foot.appendChild(a_('#' === p.file.charAt(0) ? p.file : p.file, '上一章 · ' + p.short));
    }
    if (ci >= 0 && ci < CHAPTERS.length - 1) {
      var n = CHAPTERS[ci + 1];
      foot.appendChild(a_(n.file, '下一章 · ' + n.short));
    }
    aside.appendChild(foot);
    document.body.appendChild(aside);
  }

  function buildChapterFooter() {
    var main = $('main.content');
    var ci = chapterIndex(currentChapterId());
    if (!main || ci < 0) return;
    var nav = el('nav', 'chapter-nav');
    if (ci > 0) {
      var p = CHAPTERS[ci - 1];
      nav.appendChild(el('a', 'prev', '<span class="dir">← 上一章</span><span class="t">' + esc(p.no + ' · ' + p.title) + '</span>'));
      nav.lastChild.href = p.file;
    } else {
      nav.appendChild(el('a', 'prev disabled', '<span class="dir">← 上一章</span><span class="t">已是第一章</span>'));
    }
    if (ci < CHAPTERS.length - 1) {
      var n = CHAPTERS[ci + 1];
      nav.appendChild(el('a', 'next', '<span class="dir">下一章 →</span><span class="t">' + esc(n.no + ' · ' + n.title) + '</span>'));
      nav.lastChild.href = n.file;
    } else {
      var last = el('a', 'next', '<span class="dir">→ 下一章</span><span class="t">已到最后一章</span>');
      last.href = 'index.html';
      nav.appendChild(last);
    }
    main.appendChild(nav);
  }

  function esc(s) {
    return String(s).replace(/[&<>"]/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c];
    });
  }

  /* ---------- 滚动高亮 + 阅读进度 + 返回顶部 ---------- */
  function setupScroll() {
    var tocLinks = $$('#toc a');
    var headings = tocLinks.map(function (a) {
      var id = decodeURIComponent(a.getAttribute('href').slice(1));
      return document.getElementById(id);
    }).filter(Boolean);
    if (!headings.length) return;
    var active = null;
    var progress = $('#read-progress');
    var backTop = el('button', '', '↑');
    backTop.id = 'back-top';
    backTop.title = '回到顶部';
    backTop.type = 'button';
    backTop.addEventListener('click', function () { window.scrollTo({ top: 0, behavior: 'smooth' }); });
    document.body.appendChild(backTop);

    var ticking = false;
    function onScroll() {
      if (ticking) return;
      ticking = true;
      window.requestAnimationFrame(function () {
        ticking = false;
        var top = window.scrollY + 110;
        var found = headings[0];
        for (var i = 0; i < headings.length; i++) {
          if (headings[i].offsetTop <= top) found = headings[i]; else break;
        }
        if (found !== active) {
          if (active) active.classList.remove('active');
          var link = document.querySelector('#toc a[href="#' + CSS.escape(found.id) + '"]');
          if (link) {
            link.classList.add('active');
            if (link.parentElement.parentElement.parentElement === document.getElementById('toc') ||
                link.parentElement.parentElement === document.getElementById('toc')) {
              // nothing
            }
          }
          active = found;
        }
        var h = document.documentElement.scrollHeight - window.innerHeight;
        if (progress) progress.style.width = (h > 0 ? (window.scrollY / h) * 100 : 0) + '%';
        if (backTop) backTop.classList.toggle('show', window.scrollY > 700);
      });
    }
    window.addEventListener('scroll', onScroll, { passive: true });
    onScroll();
  }

  /* ---------- 代码块美化与复制 ---------- */
  function setupCodeBlocks() {
    $$('main.content pre').forEach(function (pre) {
      var wrapper = pre.closest('.code-block');
      if (!wrapper) {
        wrapper = el('div', 'code-block');
        pre.parentNode.insertBefore(wrapper, pre);
        wrapper.appendChild(pre);
      }
      if (wrapper.querySelector('.code-head')) return;
      var code = pre.querySelector('code');
      var lang = 'code';
      if (code && code.className) {
        var m = /language-([\w+-]+)/.exec(code.className);
        if (m) lang = m[1];
      }
      var head = el('div', 'code-head');
      var langEl = el('span', 'code-lang', esc(lang.toUpperCase() === 'PYTHON' ? 'Python' : lang));
      head.appendChild(langEl);
      var btn = el('button', 'copy-btn', '复制');
      btn.type = 'button';
      btn.addEventListener('click', function () {
        var text = pre.innerText;
        var done = function () {
          btn.textContent = '已复制 ✓';
          setTimeout(function () { btn.textContent = '复制'; }, 1600);
        };
        if (navigator.clipboard && navigator.clipboard.writeText) {
          navigator.clipboard.writeText(text).then(done, function () { fallback(); });
        } else { fallback(); }
        function fallback() {
          var ta = document.createElement('textarea');
          ta.value = text;
          ta.style.position = 'fixed';
          ta.style.opacity = '0';
          document.body.appendChild(ta);
          ta.select();
          try { document.execCommand('copy'); done(); } catch (e) { /* ignore */ }
          document.body.removeChild(ta);
        }
      });
      head.appendChild(btn);
      wrapper.insertBefore(head, wrapper.firstChild);
    });
  }

  /* ---------- 图片放大 ---------- */
  function setupLightbox() {
    var box = el('div');
    box.id = 'lightbox';
    box.innerHTML = '<span class="lb-close">×</span><img alt="放大的图片">';
    document.body.appendChild(box);
    var img = box.querySelector('img');
    function close() { box.classList.remove('open'); }
    box.addEventListener('click', close);
    document.addEventListener('keydown', function (e) { if (e.key === 'Escape') close(); });
    $$('main.content figure.fig img').forEach(function (im) {
      im.addEventListener('click', function () {
        img.src = im.currentSrc || im.src;
        img.alt = im.alt || '';
        box.classList.add('open');
      });
    });
  }

  /* ---------- 初始化 ---------- */
  function init() {
    var hasChapter = !!$('main.content');
    if (hasChapter && document.body.classList.contains('chapter-page')) {
      buildTopnav();
      decorateHeadings();
      buildSidebar();
      buildChapterFooter();
      setupScroll();
      setupCodeBlocks();
      setupLightbox();
    }
    // 数学公式
    if (window.renderMathInElement) {
      window.renderMathInElement(document.body, {
        delimiters: [
          { left: '$$', right: '$$', display: true },
          { left: '\\[', right: '\\]', display: true },
          { left: '$', right: '$', display: false },
          { left: '\\(', right: '\\)', display: false }
        ],
        throwOnError: false,
        strict: false,
        trust: function () { return true; }
      });
    }
    // 代码高亮
    if (window.hljs) {
      $$('pre code').forEach(function (block) {
        try { window.hljs.highlightElement(block); } catch (e) { /* ignore */ }
      });
    }
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
  } else {
    init();
  }
})();
