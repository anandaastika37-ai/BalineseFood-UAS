import MainLayout from "../layouts/mainLayout";
import heroSectionImg from "../../assets/heroSectionImg.jpeg";

export default function HomePage() {
  return (
    <MainLayout>
      <section
        className="flex min-h-screen flex-col justify-between bg-cover bg-right bg-no-repeat font-poppins text-white"
        style={{
          backgroundImage: `linear-gradient(to bottom, rgba(0,0,0,0.55), transparent 30%), linear-gradient(to top, rgba(12,10,9,0.9), transparent 45%), linear-gradient(to right, rgba(12,10,9,0.92), rgba(12,10,9,0.65) 45%, rgba(12,10,9,0.1)), url(${heroSectionImg})`,
        }}
      >
        {/* Konten utama */}
        <div className="flex w-full flex-1 flex-col justify-center px-6 pb-12 pt-28 lg:px-16">
          <p className="mb-4 text-sm font-semibold uppercase tracking-[0.3em] text-amber-500">
            The Island of Flavors
          </p>
          <h1 className="max-w-2xl font-montserrat text-4xl font-extrabold leading-tight md:text-6xl">
            Discover the Taste of <span className="text-amber-500">Bali</span>
          </h1>
          <p className="mt-5 max-w-md leading-relaxed text-white/80">
            Explore traditional dishes, local ingredients, and the stories behind them.
          </p>

          {/* Form pencarian */}
          <form className="mt-8 flex max-w-lg gap-2 rounded-full bg-white p-2">
            <input
              type="search"
              name="keyword"
              aria-label="Search Balinese food"
              placeholder="Search ayam betutu, lawar..."
              className="min-w-0 flex-1 rounded-full px-4 text-stone-900 outline-none focus:ring-2 focus:ring-amber-600"
            />
            <button type="submit" className="rounded-full bg-amber-700 px-6 py-3 font-semibold transition-colors hover:bg-amber-800">
              Search
            </button>
          </form>

          {/* Tombol */}
          <div className="mt-6 flex flex-wrap gap-4">
            <a href="#" className="rounded-full bg-amber-700 px-7 py-3 font-semibold transition-colors hover:bg-amber-800">
              Explore Food
            </a>
            <a href="#" className="rounded-full border border-white/50 px-7 py-3 font-semibold transition-colors hover:bg-white hover:text-stone-900">
              Read Stories
            </a>
          </div>
        </div>

        {/* Menu bawah */}
        <div className="grid gap-6 px-6 pb-10 md:grid-cols-3 lg:px-16">
          <a href="#" className="border-t border-white/30 pt-4 transition-colors hover:border-amber-500">
            <h2 className="font-montserrat text-lg font-bold">Traditional Dishes</h2>
            <p className="mt-1 text-sm text-white/70">From ayam betutu to lawar.</p>
          </a>
          <a href="#" className="border-t border-white/30 pt-4 transition-colors hover:border-amber-500">
            <h2 className="font-montserrat text-lg font-bold">Local Ingredients</h2>
            <p className="mt-1 text-sm text-white/70">The spices behind base genep.</p>
          </a>
          <a href="#" className="border-t border-white/30 pt-4 transition-colors hover:border-amber-500">
            <h2 className="font-montserrat text-lg font-bold">Food Stories</h2>
            <p className="mt-1 text-sm text-white/70">The history and traditions on every plate.</p>
          </a>
        </div>
      </section>
    </MainLayout>
  );
}