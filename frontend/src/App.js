import React, { useState, useEffect, useMemo } from 'react';
import { BrowserRouter, Routes, Route } from 'react-router-dom';
import axios from 'axios';
import { Search, Heart, Clock, Download, Star, BookOpen, Scale, AlertTriangle, Trash2, ExternalLink } from 'lucide-react';
import { Button } from './components/ui/button';
import { Input } from './components/ui/input';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from './components/ui/card';
import { Badge } from './components/ui/badge';
import { Tabs, TabsContent, TabsList, TabsTrigger } from './components/ui/tabs';
import { toast } from 'sonner';
import './App.css';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

// Classification color mapping
const getClassificationColor = (classification) => {
  if (classification.includes('Murder')) return 'bg-red-900 text-red-100';
  if (classification.includes('Level 1') || classification.includes('Level 2') || classification.includes('Level 3')) return 'bg-red-700 text-red-100';
  if (classification.includes('Level 4') || classification.includes('Level 5') || classification.includes('Level 6')) return 'bg-orange-600 text-orange-100';
  if (classification.includes('Class A Misdemeanor')) return 'bg-yellow-600 text-yellow-100';
  if (classification.includes('Class B Misdemeanor')) return 'bg-yellow-500 text-yellow-100';
  if (classification.includes('Class C Misdemeanor')) return 'bg-yellow-400 text-yellow-900';
  if (classification.includes('Class A Infraction')) return 'bg-blue-500 text-blue-100';
  if (classification.includes('Class B Infraction')) return 'bg-blue-400 text-blue-100';
  if (classification.includes('Class C Infraction')) return 'bg-blue-300 text-blue-900';
  return 'bg-gray-500 text-gray-100';
};

// Classification icon mapping
const getClassificationIcon = (classification) => {
  if (classification.includes('Murder') || classification.includes('Level 1') || classification.includes('Level 2')) {
    return <AlertTriangle className="w-4 h-4" />;
  }
  if (classification.includes('Felony')) {
    return <Scale className="w-4 h-4" />;
  }
  return <BookOpen className="w-4 h-4" />;
};

function SearchResults({ codes, onAddFavorite, favorites, searchTerm }) {
  const highlightText = (text, highlight) => {
    if (!highlight.trim()) return text;
    const regex = new RegExp(`(${highlight.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')})`, 'gi');
    const parts = text.split(regex);
    return parts.map((part, index) =>
      regex.test(part) ? (
        <mark key={index} className="bg-blue-200 text-blue-900 px-1 rounded">{part}</mark>
      ) : (
        part
      )
    );
  };

  const isFavorited = (codeId) => favorites.some(fav => fav.ic_code_id === codeId);

  return (
    <div className="space-y-4">
      {codes.length === 0 ? (
        <Card className="border-dashed border-2 border-gray-300">
          <CardContent className="text-center py-8">
            <Search className="w-12 h-12 mx-auto text-gray-400 mb-4" />
            <h3 className="text-lg font-semibold text-gray-600 mb-2">No Results Found</h3>
            <p className="text-gray-500">Try searching for different terms like "speed", "battery", or "theft"</p>
          </CardContent>
        </Card>
      ) : (
        codes.map((code) => (
          <Card key={code.id} className="hover:shadow-lg transition-all duration-300 border-l-4 border-l-blue-500" data-testid={`search-result-${code.ic_code}`}>
            <CardHeader className="pb-3">
              <div className="flex items-start justify-between">
                <div className="flex-1">
                  <CardTitle className="text-lg font-bold text-gray-900 mb-1">
                    IC {highlightText(code.ic_code, searchTerm)}
                  </CardTitle>
                  <CardDescription className="text-base font-medium text-gray-700">
                    {highlightText(code.title, searchTerm)}
                  </CardDescription>
                </div>
                <Button
                  variant="ghost"
                  size="sm"
                  onClick={() => onAddFavorite(code)}
                  data-testid={`favorite-button-${code.ic_code}`}
                  className={`ml-2 ${isFavorited(code.id) ? 'text-red-500' : 'text-gray-400'} hover:text-red-500`}
                >
                  <Heart className={`w-4 h-4 ${isFavorited(code.id) ? 'fill-current' : ''}`} />
                </Button>
              </div>
            </CardHeader>
            <CardContent>
              <p className="text-gray-600 mb-4 leading-relaxed">
                {highlightText(code.description, searchTerm)}
              </p>
              <div className="flex items-center justify-between">
                <Badge
                  className={`${getClassificationColor(code.full_classification)} flex items-center gap-1 px-3 py-1 text-sm font-medium`}
                >
                  {getClassificationIcon(code.full_classification)}
                  {code.full_classification}
                </Badge>
                <Button
                  variant="outline"
                  size="sm"
                  className="text-blue-600 hover:text-blue-800 hover:bg-blue-50"
                  data-testid={`view-details-${code.ic_code}`}
                >
                  <ExternalLink className="w-3 h-3 mr-1" />
                  View Details
                </Button>
              </div>
            </CardContent>
          </Card>
        ))
      )}
    </div>
  );
}

function FavoritesList({ favorites, onRemoveFavorite }) {
  return (
    <div className="space-y-4">
      {favorites.length === 0 ? (
        <Card className="border-dashed border-2 border-gray-300">
          <CardContent className="text-center py-8">
            <Heart className="w-12 h-12 mx-auto text-gray-400 mb-4" />
            <h3 className="text-lg font-semibold text-gray-600 mb-2">No Favorites Yet</h3>
            <p className="text-gray-500">Add IC codes to your favorites for quick access</p>
          </CardContent>
        </Card>
      ) : (
        favorites.map((favorite) => (
          <Card key={favorite.id} className="hover:shadow-lg transition-all duration-300 border-l-4 border-l-red-500" data-testid={`favorite-item-${favorite.ic_code}`}>
            <CardHeader className="pb-3">
              <div className="flex items-start justify-between">
                <div className="flex-1">
                  <CardTitle className="text-lg font-bold text-gray-900 mb-1">
                    IC {favorite.ic_code}
                  </CardTitle>
                  <CardDescription className="text-base font-medium text-gray-700">
                    {favorite.title}
                  </CardDescription>
                </div>
                <Button
                  variant="ghost"
                  size="sm"
                  onClick={() => onRemoveFavorite(favorite.id)}
                  className="ml-2 text-red-500 hover:text-red-700 hover:bg-red-50"
                  data-testid={`remove-favorite-${favorite.ic_code}`}
                >
                  <Trash2 className="w-4 h-4" />
                </Button>
              </div>
            </CardHeader>
            <CardContent>
              <p className="text-gray-600 mb-4 leading-relaxed">
                {favorite.description}
              </p>
              <div className="flex items-center justify-between">
                <Badge
                  className={`${getClassificationColor(favorite.full_classification)} flex items-center gap-1 px-3 py-1 text-sm font-medium`}
                >
                  {getClassificationIcon(favorite.full_classification)}
                  {favorite.full_classification}
                </Badge>
                <span className="text-xs text-gray-400">
                  Added {new Date(favorite.created_at).toLocaleDateString()}
                </span>
              </div>
            </CardContent>
          </Card>
        ))
      )}
    </div>
  );
}

function SearchHistory({ history, onClearHistory }) {
  const groupedHistory = useMemo(() => {
    const groups = {};
    history.forEach(item => {
      const date = new Date(item.timestamp).toDateString();
      if (!groups[date]) groups[date] = [];
      groups[date].push(item);
    });
    return groups;
  }, [history]);

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h2 className="text-xl font-bold text-gray-900">Search History</h2>
        {history.length > 0 && (
          <Button
            variant="outline"
            size="sm"
            onClick={onClearHistory}
            className="text-red-600 hover:text-red-700 hover:bg-red-50"
            data-testid="clear-history-button"
          >
            <Trash2 className="w-4 h-4 mr-2" />
            Clear History
          </Button>
        )}
      </div>

      {history.length === 0 ? (
        <Card className="border-dashed border-2 border-gray-300">
          <CardContent className="text-center py-8">
            <Clock className="w-12 h-12 mx-auto text-gray-400 mb-4" />
            <h3 className="text-lg font-semibold text-gray-600 mb-2">No Search History</h3>
            <p className="text-gray-500">Your recent searches will appear here</p>
          </CardContent>
        </Card>
      ) : (
        Object.entries(groupedHistory).map(([date, searches]) => (
          <Card key={date} className="shadow-sm">
            <CardHeader className="pb-2">
              <CardTitle className="text-sm font-medium text-gray-600">{date}</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="space-y-2">
                {searches.map((search, index) => (
                  <div key={`${search.id}-${index}`} className="flex items-center justify-between py-2 px-3 bg-gray-50 rounded-lg" data-testid={`history-item-${search.search_term}`}>
                    <span className="text-sm text-gray-700 font-medium">{search.search_term}</span>
                    <span className="text-xs text-gray-400">
                      {new Date(search.timestamp).toLocaleTimeString()}
                    </span>
                  </div>
                ))}
              </div>
            </CardContent>
          </Card>
        ))
      )}
    </div>
  );
}

function ICCodeSearchApp() {
  const [searchTerm, setSearchTerm] = useState('');
  const [searchResults, setSearchResults] = useState([]);
  const [favorites, setFavorites] = useState([]);
  const [searchHistory, setSearchHistory] = useState([]);
  const [isLoading, setIsLoading] = useState(false);
  const [activeTab, setActiveTab] = useState('search');

  // Debounced search
  useEffect(() => {
    const timeoutId = setTimeout(() => {
      if (searchTerm.trim()) {
        performSearch(searchTerm);
      } else {
        setSearchResults([]);
      }
    }, 300);

    return () => clearTimeout(timeoutId);
  }, [searchTerm]);

  // Load initial data
  useEffect(() => {
    loadFavorites();
    loadSearchHistory();
  }, []);

  const performSearch = async (term) => {
    if (!term.trim()) return;
    
    setIsLoading(true);
    try {
      const response = await axios.get(`${API}/search?q=${encodeURIComponent(term)}&limit=20`);
      setSearchResults(response.data);
    } catch (error) {
      console.error('Search error:', error);
      toast.error('Failed to search IC codes');
    } finally {
      setIsLoading(false);
    }
  };

  const loadFavorites = async () => {
    try {
      const response = await axios.get(`${API}/favorites`);
      setFavorites(response.data);
    } catch (error) {
      console.error('Load favorites error:', error);
    }
  };

  const loadSearchHistory = async () => {
    try {
      const response = await axios.get(`${API}/history?limit=50`);
      setSearchHistory(response.data);
    } catch (error) {
      console.error('Load history error:', error);
    }
  };

  const addToFavorites = async (code) => {
    try {
      await axios.post(`${API}/favorites`, { ic_code_id: code.id });
      await loadFavorites();
      toast.success(`Added IC ${code.ic_code} to favorites`);
    } catch (error) {
      console.error('Add favorite error:', error);
      toast.error('Failed to add to favorites');
    }
  };

  const removeFavorite = async (favoriteId) => {
    try {
      await axios.delete(`${API}/favorites/${favoriteId}`);
      await loadFavorites();
      toast.success('Removed from favorites');
    } catch (error) {
      console.error('Remove favorite error:', error);
      toast.error('Failed to remove favorite');
    }
  };

  const clearSearchHistory = async () => {
    try {
      await axios.delete(`${API}/history`);
      setSearchHistory([]);
      toast.success('Search history cleared');
    } catch (error) {
      console.error('Clear history error:', error);
      toast.error('Failed to clear history');
    }
  };

  const exportFavorites = async () => {
    try {
      const response = await axios.get(`${API}/export/favorites`);
      const blob = new Blob([JSON.stringify(response.data, null, 2)], { type: 'application/json' });
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.style.display = 'none';
      a.href = url;
      a.download = `ic-codes-favorites-${new Date().toISOString().split('T')[0]}.json`;
      document.body.appendChild(a);
      a.click();
      window.URL.revokeObjectURL(url);
      toast.success('Favorites exported successfully');
    } catch (error) {
      console.error('Export error:', error);
      toast.error('Failed to export favorites');
    }
  };

  const exportSearchHistory = async () => {
    try {
      const response = await axios.get(`${API}/export/search-history`);
      const blob = new Blob([JSON.stringify(response.data, null, 2)], { type: 'application/json' });
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.style.display = 'none';
      a.href = url;
      a.download = `ic-codes-search-history-${new Date().toISOString().split('T')[0]}.json`;
      document.body.appendChild(a);
      a.click();
      window.URL.revokeObjectURL(url);
      toast.success('Search history exported successfully');
    } catch (error) {
      console.error('Export error:', error);
      toast.error('Failed to export search history');
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-50 via-blue-50 to-indigo-100" data-testid="main-app">
      <div className="container mx-auto px-4 py-8 max-w-4xl">
        {/* Header */}
        <div className="text-center mb-8">
          <div className="inline-flex items-center justify-center w-16 h-16 bg-blue-600 text-white rounded-full mb-4">
            <Scale className="w-8 h-8" />
          </div>
          <h1 className="text-4xl font-bold text-gray-900 mb-2">Indiana IC Codes Search</h1>
          <p className="text-lg text-gray-600">Search and explore Indiana Criminal and Traffic Codes</p>
        </div>

        {/* Search Bar */}
        <div className="mb-8">
          <div className="relative max-w-2xl mx-auto">
            <Search className="absolute left-4 top-1/2 transform -translate-y-1/2 text-gray-400 w-5 h-5" />
            <Input
              type="text"
              placeholder="Search IC codes (e.g., 'speed', 'battery', '9-21-5-2')"
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
              className="pl-12 pr-4 py-4 text-lg border-2 border-gray-200 focus:border-blue-500 focus:ring-2 focus:ring-blue-200 rounded-xl shadow-sm"
              data-testid="search-input"
            />
            {isLoading && (
              <div className="absolute right-4 top-1/2 transform -translate-y-1/2">
                <div className="animate-spin rounded-full h-5 w-5 border-b-2 border-blue-600"></div>
              </div>
            )}
          </div>
        </div>

        {/* Tabs */}
        <Tabs value={activeTab} onValueChange={setActiveTab} className="w-full">
          <TabsList className="grid w-full grid-cols-3 mb-6 bg-white shadow-sm" data-testid="main-tabs">
            <TabsTrigger value="search" className="flex items-center gap-2" data-testid="search-tab">
              <Search className="w-4 h-4" />
              Search Results
              {searchResults.length > 0 && (
                <Badge variant="secondary" className="ml-1 text-xs">{searchResults.length}</Badge>
              )}
            </TabsTrigger>
            <TabsTrigger value="favorites" className="flex items-center gap-2" data-testid="favorites-tab">
              <Heart className="w-4 h-4" />
              Favorites
              {favorites.length > 0 && (
                <Badge variant="secondary" className="ml-1 text-xs">{favorites.length}</Badge>
              )}
            </TabsTrigger>
            <TabsTrigger value="history" className="flex items-center gap-2" data-testid="history-tab">
              <Clock className="w-4 h-4" />
              History
            </TabsTrigger>
          </TabsList>

          <TabsContent value="search" className="space-y-6">
            <div className="flex items-center justify-between">
              <h2 className="text-xl font-bold text-gray-900">
                {searchTerm ? `Search Results for "${searchTerm}"` : 'Search Results'}
              </h2>
              {searchResults.length > 0 && (
                <Badge variant="outline" className="text-sm">
                  {searchResults.length} result{searchResults.length !== 1 ? 's' : ''}
                </Badge>
              )}
            </div>
            <SearchResults
              codes={searchResults}
              onAddFavorite={addToFavorites}
              favorites={favorites}
              searchTerm={searchTerm}
            />
          </TabsContent>

          <TabsContent value="favorites" className="space-y-6">
            <div className="flex items-center justify-between">
              <h2 className="text-xl font-bold text-gray-900">Your Favorites</h2>
              {favorites.length > 0 && (
                <Button
                  variant="outline"
                  onClick={exportFavorites}
                  className="flex items-center gap-2"
                  data-testid="export-favorites-button"
                >
                  <Download className="w-4 h-4" />
                  Export Favorites
                </Button>
              )}
            </div>
            <FavoritesList favorites={favorites} onRemoveFavorite={removeFavorite} />
          </TabsContent>

          <TabsContent value="history" className="space-y-6">
            <div className="flex items-center justify-between">
              <h2 className="text-xl font-bold text-gray-900">Search History</h2>
              {searchHistory.length > 0 && (
                <Button
                  variant="outline"
                  onClick={exportSearchHistory}
                  className="flex items-center gap-2"
                  data-testid="export-history-button"
                >
                  <Download className="w-4 h-4" />
                  Export History
                </Button>
              )}
            </div>
            <SearchHistory history={searchHistory} onClearHistory={clearSearchHistory} />
          </TabsContent>
        </Tabs>

        {/* Footer */}
        <div className="mt-16 text-center text-gray-500 border-t pt-8">
          <p className="mb-2">Indiana IC Codes Search Tool</p>
          <p className="text-sm">
            Search through Indiana Criminal and Traffic Codes with real-time results
          </p>
        </div>
      </div>
    </div>
  );
}

function App() {
  return (
    <div className="App">
      <BrowserRouter>
        <Routes>
          <Route path="/" element={<ICCodeSearchApp />} />
        </Routes>
      </BrowserRouter>
    </div>
  );
}

export default App;