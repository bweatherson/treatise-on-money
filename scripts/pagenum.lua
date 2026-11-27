-- Page-number markers are written as [23]{#v1p23 .pagenum}.
-- HTML keeps them as styled spans; LaTeX puts them in the margin;
-- other formats drop them.
function Span(el)
  if el.classes:includes("pagenum") then
    if FORMAT:match("html") then
      return el
    elseif FORMAT:match("latex") then
      local n = pandoc.utils.stringify(el.content)
      return pandoc.RawInline("latex", "\\marginpar{\\footnotesize[" .. n .. "]}")
    else
      return {}
    end
  end
end
