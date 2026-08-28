/* Keep the PDF table-of-contents design while making each existing row an ADT link. */
(() => {
  const entries = {
    pg003_n0005: ["Shukurani", 4, "pg004_sec001.html"],
    pg003_n0007: ["Utangulizi", 5, "pg005_sec001.html"],
    pg003_n0009: ["Sura ya Kwanza", 7, "pg007_sec001.html"],
    pg003_n0010: ["Wajibu na haki za mtoto katika jamii na Taifa", 7, "pg007_sec001.html"],
    pg003_n0012: ["Sura ya Pili", 28, "pg028_sec001.html"],
    pg003_n0013: ["Maendeleo ya jamii kabla ya ukoloni", 28, "pg028_sec001.html"],
    pg003_n0015: ["Sura ya Tatu", 48, "pg048_sec001.html"],
    pg003_n0016: ["Sayansi na teknolojia za asili kabla ya ukoloni", 48, "pg048_sec001.html"],
    pg003_n0018: ["Sura ya Nne", 86, "pg086_sec001.html"],
    pg003_n0019: ["Shughuli za uchumi kabla ya ukoloni", 86, "pg086_sec001.html"],
    pg003_n0021: ["Sura ya Tano", 106, "pg106_sec001.html"],
    pg003_n0022: ["Ushirikiano na uhusiano wa kijamii na kiuchumi", 106, "pg106_sec001.html"],
    pg003_n0024: ["Sura ya Sita", 121, "pg121_sec001.html"],
    pg003_n0025: ["Mamlaka za jadi kabla ya ukoloni", 121, "pg121_sec001.html"],
    pg003_n0027: ["Sura ya Saba", 143, "pg143_sec001.html"],
    pg003_n0028: ["Mamlaka za jadi katika ukuzaji na utunzaji wa maadili", 143, "pg143_sec001.html"],
    pg003_n0030: ["Sura ya Nane", 157, "pg157_sec001.html"],
    pg003_n0031: ["Alama za Taifa na utambulisho wa Taifa", 157, "pg157_sec001.html"],
  };

  const makeLinks = () => {
    for (const [id, [title, page, href]] of Object.entries(entries)) {
      const narration = document.querySelector(`[data-id="${id}"]`);
      const visual = narration?.nextElementSibling;
      if (!narration || !visual || visual.tagName === "A") continue;

      narration.textContent = `${title} ${page}`;
      narration.setAttribute("aria-hidden", "true");
      narration.style.display = "none";

      const link = document.createElement("a");
      link.href = href;
      link.className = visual.className;
      link.style.color = "inherit";
      link.style.textDecoration = "none";
      link.setAttribute("aria-label", `Kiungo cha ${title}. Ukurasa wa ${page}.`);
      link.innerHTML = visual.innerHTML;

      const parts = link.querySelectorAll('[aria-hidden="true"]');
      if (parts.length >= 2) {
        parts[0].textContent = title;
        parts[parts.length - 1].textContent = String(page);
      }
      visual.replaceWith(link);
    }
  };

  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", makeLinks, { once: true });
  else makeLinks();
})();
