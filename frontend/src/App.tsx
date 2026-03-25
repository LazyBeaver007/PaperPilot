import { useState } from "react";
import { Sidebar } from "./components/layout/Sidebar";
import { LibraryPage } from "./pages/LibraryPage";

export default function App() {
  const [filters, setFilters] = useState({
    query: "",
    year: "",
  });

  return (
    <div className="flex min-h-screen bg-slate-950 text-slate-50">
      <Sidebar filters={filters} onFiltersChange={setFilters} />
      <LibraryPage filters={filters} />
    </div>
  );
}
