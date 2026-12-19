import DOMPurify from 'dompurify'

// 与后端清洗规则保持同类的保守白名单，作为富文本渲染前的第二道防线
const ALLOWED_TAGS = [
  'p', 'br', 'div', 'span', 'strong', 'b', 'em', 'i', 'u', 's', 'del', 'ins',
  'sub', 'sup', 'blockquote', 'pre', 'code', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6',
  'ul', 'ol', 'li', 'dl', 'dt', 'dd', 'a', 'img', 'video', 'source', 'track',
  'figure', 'figcaption', 'table', 'thead', 'tbody', 'tfoot', 'tr', 'th', 'td',
  'caption', 'colgroup', 'col', 'hr', 'mark', 'small',
]

const ALLOWED_ATTR = [
  'class', 'style', 'title', 'href', 'rel', 'src', 'alt', 'width', 'height',
  'loading', 'poster', 'controls', 'preload', 'playsinline', 'muted', 'loop',
  'type', 'kind', 'srclang', 'label', 'default', 'border', 'cellpadding',
  'cellspacing', 'colspan', 'rowspan', 'scope', 'align', 'valign', 'span',
  'start', 'value',
]

export function sanitizeArticleHtml(html) {
  if (typeof html !== 'string' || !html.trim()) return ''
  return DOMPurify.sanitize(html, {
    ALLOWED_TAGS,
    ALLOWED_ATTR,
    ALLOW_DATA_ATTR: false,
    ALLOW_ARIA_ATTR: false,
    FORBID_TAGS: ['script', 'style', 'iframe', 'object', 'embed', 'form', 'input', 'button', 'textarea', 'select', 'svg', 'math'],
  })
}
