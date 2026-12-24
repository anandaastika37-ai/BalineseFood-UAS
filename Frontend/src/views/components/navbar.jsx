import { useEffect, useRef, useState } from "react";
import { FontAwesomeIcon } from "@fortawesome/react-fontawesome";
import { faBars, faXmark, faMagnifyingGlass, faArrowRight, faChevronRight } from "@fortawesome/free-solid-svg-icons";
import logo from "../../assets/logo.png";

const menu = ["Home", "Explore", "Ingredients", "Stories"];

export default function Navbar() {
  const [panel, setPanel] = useState(null); // panel ponsel: null, "menu", atau "search"
  const [scrolled, setScrolled] = useState(false);
  const [searchOpen, setSearchOpen] = useState(false); // pencarian desktop
  const [query, setQuery] = useState("");
  const inputRef = useRef(null);

  const togglePanel = (name) => setPanel(panel === name ? null : name);

  useEffect(() => {
    if (searchOpen) inputRef.current?.focus();
  }, [searchOpen]);

  useEffect(() => {
    const onScroll = () => setScrolled(window.scrollY > 20);
    onScroll();
    window.addEventListener("scroll", onScroll);
    return () => window.removeEventListener("scroll", onScroll);
  }, []);

  // Tutup semua panel saat berpindah antara ukuran ponsel dan desktop
  useEffect(() => {
    const desktop = window.matchMedia("(min-width: 80rem)"); // sama dengan xl
    const reset = () => {
      setPanel(null);
      setSearchOpen(false);
    };
    desktop.addEventListener("change", reset);
    return () => desktop.removeEventListener("change", reset);
  }, []);

  return (
    <nav
      className={`fixed inset-x-0 top-0 z-50 border-b font-poppins text-white transition-colors duration-300 ${
        scrolled || panel
          ? "border-white/10 bg-stone-950/90 shadow-lg backdrop-blur-md"
          : "border-white/15 bg-transparent"
      }`}
    >
      <div className="relative flex w-full items-center justify-between px-4 py-3 sm:px-6 sm:py-4 lg:px-16">
        <a href="#" className="flex shrink-0 items-center gap-2">
          <img src={logo} alt="" className="h-8 w-auto object-contain sm:h-10" />
          <span className="font-montserrat text-xl font-bold tracking-tight sm:text-2xl">
            Balinese<span className="text-amber-500">Food</span>
          </span>
        </a>

        {/* Menu desktop di tengah */}
        <ul className="absolute left-1/2 top-1/2 hidden -translate-x-1/2 -translate-y-1/2 gap-8 text-sm font-normal xl:flex">
          {menu.map((item) => (
            <li key={item}>
              <a
                href="#"
                className="relative py-2 text-white/90 after:absolute after:bottom-0 after:left-1/2 after:h-0.5 after:w-0 after:-translate-x-1/2 after:rounded-full after:bg-amber-500 after:transition-all hover:text-white hover:after:w-full"
              >
                {item}
              </a>
            </li>
          ))}
        </ul>

        {/* Kanan desktop */}
        <div className="hidden items-center gap-3 xl:flex">
          <div className="relative h-11 w-11">
            <form
              onSubmit={(e) => e.preventDefault()}
              onKeyDown={(e) => e.key === "Escape" && setSearchOpen(false)}
              className={`absolute right-0 top-0 flex h-11 items-center overflow-hidden rounded-full border transition-all duration-500 ease-out ${
                searchOpen
                  ? "w-40 border-amber-600/70 bg-stone-950/90 shadow-xl 2xl:w-72"
                  : "w-11 border-white/30 bg-white/10"
              }`}
            >
              <input
                ref={inputRef}
                type="search"
                value={query}
                onChange={(e) => setQuery(e.target.value)}
                placeholder="Search..."
                aria-label="Search food"
                tabIndex={searchOpen ? 0 : -1}
                className={`min-w-0 flex-1 bg-transparent text-sm outline-none placeholder:text-white/60 ${
                  searchOpen ? "pl-5 opacity-100" : "w-0 opacity-0"
                }`}
              />
              <button
                type="button"
                onClick={() => setSearchOpen(!searchOpen)}
                aria-label={searchOpen ? "Tutup pencarian" : "Buka pencarian"}
                aria-expanded={searchOpen}
                className="h-full w-10.5 shrink-0 rounded-full hover:bg-white/15"
              >
                <FontAwesomeIcon icon={searchOpen ? faXmark : faMagnifyingGlass} />
              </button>
            </form>
          </div>

          <a
            href="#"
            className="group flex items-center gap-4 whitespace-nowrap rounded-full bg-amber-700 py-1.5 pl-6 pr-1.5 shadow-lg shadow-black/30 transition-colors hover:bg-amber-800"
          >
            <span className="leading-tight">
              <span className="block text-sm font-medium">Discover Bali</span>
              <span className="block text-[11px] text-amber-100">Taste the island’s flavors</span>
            </span>
            <span className="grid h-9 w-9 place-items-center rounded-full bg-white text-amber-800 transition-transform group-hover:translate-x-0.5">
              <FontAwesomeIcon icon={faArrowRight} />
            </span>
          </a>
        </div>

        {/* Tombol ponsel */}
        <div className="flex items-center gap-2 xl:hidden">
          <button
            type="button"
            onClick={() => togglePanel("search")}
            aria-label="Search"
            aria-expanded={panel === "search"}
            className="h-10 w-10 rounded-full border border-white/30 bg-white/10"
          >
            <FontAwesomeIcon icon={panel === "search" ? faXmark : faMagnifyingGlass} />
          </button>
          <button
            type="button"
            onClick={() => togglePanel("menu")}
            aria-label="Menu"
            aria-expanded={panel === "menu"}
            className="h-10 w-10 rounded-full bg-amber-700"
          >
            <FontAwesomeIcon icon={panel === "menu" ? faXmark : faBars} />
          </button>
        </div>
      </div>

      {panel === "search" && (
        <form onSubmit={(e) => e.preventDefault()} className="px-4 pb-4 sm:px-6 lg:px-16 xl:hidden">
          <label className="flex items-center gap-3 rounded-full border border-amber-600/70 bg-white/10 px-5 py-3">
            <FontAwesomeIcon icon={faMagnifyingGlass} className="text-amber-500" />
            <input
              autoFocus
              type="search"
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              placeholder="Search dishes, ingredients..."
              aria-label="Search food"
              className="min-w-0 flex-1 bg-transparent text-base outline-none placeholder:text-white/60"
            />
          </label>
        </form>
      )}

      {panel === "menu" && (
        <div className="max-h-[calc(100dvh-4rem)] overflow-y-auto px-4 pb-5 sm:px-6 lg:px-16 xl:hidden">
          <ul className="divide-y divide-white/10 border-t border-white/10">
            {menu.map((item) => (
              <li key={item}>
                <a
                  href="#"
                  onClick={() => setPanel(null)}
                  className="flex items-center justify-between py-4 font-normal hover:text-amber-400"
                >
                  {item}
                  <FontAwesomeIcon icon={faChevronRight} className="text-xs text-amber-500" />
                </a>
              </li>
            ))}
          </ul>
          <a
            href="#"
            className="mt-4 flex items-center justify-between rounded-2xl bg-amber-700 px-5 py-3 hover:bg-amber-800"
          >
            <span>
              <span className="block font-medium">Discover Bali</span>
              <span className="block text-xs text-amber-100">Taste the island’s flavors</span>
            </span>
            <FontAwesomeIcon icon={faArrowRight} />
          </a>
        </div>
      )}
    </nav>
  );
}