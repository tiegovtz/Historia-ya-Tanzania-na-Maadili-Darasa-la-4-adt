/* Keep the ADT reader navigation and remove source-PDF page-number ornaments. */
(() => {
  const roman = (value) => {
    const numerals = [[1000, "m"], [900, "cm"], [500, "d"], [400, "cd"], [100, "c"], [90, "xc"], [50, "l"], [40, "xl"], [10, "x"], [9, "ix"], [5, "v"], [4, "iv"], [1, "i"]];
    let result = "";
    for (const [number, token] of numerals) {
      while (value >= number) {
        result += token;
        value -= number;
      }
    }
    return result;
  };

  const expectedPageLabel = () => {
    const match = location.pathname.match(/(?:pg)?(\d{3})_sec001\.html$/i);
    if (!match) return null;
    const page = Number(match[1]);
    return page <= 6 ? roman(page) : String(page - 6);
  };

  const removeDecorations = () => {
    const label = expectedPageLabel();
    if (!label) return;
    const hasReaderContent = (element) => element.hasAttribute("data-id") || Boolean(element.querySelector("[data-id]"));
    const isFooterDecoration = (element) => {
      if (hasReaderContent(element)) return false;
      const text = element.textContent.trim().toLowerCase();
      const styling = `${element.className || ""} ${element.getAttribute("style") || ""}`.toLowerCase();
      return text === label || element.hasAttribute("aria-hidden") || /gradient|amber|orange|yellow|footer/.test(styling);
    };
    const markTrailingDecorations = (parent) => {
      const children = Array.from(parent.children);
      let lastContent = -1;
      children.forEach((child, index) => {
        if (hasReaderContent(child)) lastContent = index;
      });
      children.slice(lastContent + 1).forEach((child) => {
        if (isFooterDecoration(child)) child.setAttribute("data-adt-decorative-page-navigation", "true");
      });
      children.slice(0, lastContent + 1).forEach((child) => {
        if (hasReaderContent(child)) markTrailingDecorations(child);
      });
    };
    const sections = document.querySelectorAll("section[data-section-id]");
    for (const section of sections) {
      markTrailingDecorations(section);
      const finalChild = section.lastElementChild;
      if (finalChild && !finalChild.querySelector("[data-id]") && !finalChild.textContent.trim()) {
        finalChild.setAttribute("data-adt-decorative-page-navigation", "true");
      }
      for (const footer of section.querySelectorAll("footer")) {
        if (!footer.querySelector("[data-id]") && !footer.hasAttribute("data-id")) {
          footer.setAttribute("data-adt-decorative-page-navigation", "true");
        }
      }
    }
  };

  const style = document.createElement("style");
  style.textContent = "[data-adt-decorative-page-navigation=\"true\"]{display:none!important}";
  document.head.append(style);
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", removeDecorations, { once: true });
  else removeDecorations();
})();
