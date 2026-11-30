-- ajuste_latex.lua: solo para salida LaTeX.
-- 1) Reduce las ecuaciones en bloque que exceden el ancho de línea, conservando su \tag.
-- 2) Permite partir identificadores largos de código en línea tras _ . / ( = , : -
if not FORMAT:match('latex') then return {} end

local esc = { ['\\'] = '\\textbackslash{}', ['{'] = '\\{', ['}'] = '\\}', ['$'] = '\\$',
  ['&'] = '\\&', ['#'] = '\\#', ['%'] = '\\%', ['_'] = '\\_', ['^'] = '\\textasciicircum{}',
  ['~'] = '\\textasciitilde{}', ['<'] = '\\textless{}', ['>'] = '\\textgreater{}',
  ["'"] = '\\textquotesingle{}', ['`'] = '\\textasciigrave{}', ['-'] = '{-}' }
local corta = { ['_'] = true, ['.'] = true, ['/'] = true, ['('] = true, ['='] = true,
  [','] = true, [':'] = true, ['-'] = true }

local function codigo(el)
  local partes = {}
  for _, c in utf8.codes(el.text) do
    local ch = utf8.char(c)
    partes[#partes + 1] = esc[ch] or ch
    if corta[ch] and #el.text > 10 then partes[#partes + 1] = '\\allowbreak{}' end
  end
  return pandoc.RawInline('latex', '\\texttt{' .. table.concat(partes) .. '}')
end

local function ecuacion(el)
  if el.mathtype ~= 'DisplayMath' then return nil end
  local etiqueta = el.text:match('\\tag{([^}]*)}')
  -- una línea en blanco dentro del modo matemático rompe LaTeX
  local cuerpo = el.text:gsub('\\tag{[^}]*}', '')
  cuerpo = cuerpo:gsub('\n%s*\n', '\n'):gsub('^%s+', '')
  cuerpo = cuerpo:gsub('%s+$', '')
  local caja = '\\adjustbox{max width=' .. (etiqueta and '0.88' or '0.98')
    .. '\\linewidth}{$\\displaystyle ' .. cuerpo .. '$}'
  if etiqueta then caja = caja .. '\\tag{' .. etiqueta .. '}' end
  return pandoc.RawInline('latex', '\\begin{equation*}' .. caja .. '\\end{equation*}')
end

return { {
  traverse = 'topdown',
  Header = function(el) return el, false end,
  Code = codigo,
  Math = ecuacion,
} }
