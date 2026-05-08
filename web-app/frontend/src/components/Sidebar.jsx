import React from 'react';
import {
  Settings,
  Activity,
  MessageSquare,
  Trash2,
  Stethoscope,
  Pill,
  Brain,
  Heart
} from 'lucide-react';

const Sidebar = ({
  settings,
  onSettingsChange,
  quickPrompts,
  onQuickPrompt,
  onClearChat
}) => {
  return (
    <aside className="w-72 bg-white border-r border-gray-200 flex flex-col h-full">
      {/* Logo */}
      <div className="p-6 border-b border-gray-100">
        <div className="flex items-center gap-3">
          <div className="w-12 h-12 rounded-xl bg-gradient-to-br from-primary-500 to-accent-500 flex items-center justify-center">
            <Stethoscope className="w-6 h-6 text-white" />
          </div>
          <div>
            <h1 className="text-xl font-bold bg-gradient-to-r from-primary-500 to-accent-500 bg-clip-text text-transparent">
              MediBot AI
            </h1>
            <p className="text-xs text-gray-500">Health Assistant</p>
          </div>
        </div>
      </div>

      {/* Settings */}
      <div className="p-4 border-b border-gray-100">
        <h3 className="text-sm font-semibold text-gray-700 flex items-center gap-2 mb-4">
          <Settings className="w-4 h-4" />
          Settings
        </h3>

        <div className="space-y-4">
          <div>
            <label className="text-xs text-gray-500 mb-1 block">Predictions to show</label>
            <input
              type="range"
              min="1"
              max="5"
              value={settings.topK}
              onChange={(e) => onSettingsChange({ ...settings, topK: parseInt(e.target.value) })}
              className="w-full accent-primary-500"
            />
            <span className="text-xs text-gray-600">{settings.topK}</span>
          </div>

          <div>
            <label className="text-xs text-gray-500 mb-1 block">Medicines per disease</label>
            <input
              type="range"
              min="1"
              max="5"
              value={settings.numMedicines}
              onChange={(e) => onSettingsChange({ ...settings, numMedicines: parseInt(e.target.value) })}
              className="w-full accent-primary-500"
            />
            <span className="text-xs text-gray-600">{settings.numMedicines}</span>
          </div>

          <label className="flex items-center gap-2 cursor-pointer">
            <input
              type="checkbox"
              checked={settings.showImages}
              onChange={(e) => onSettingsChange({ ...settings, showImages: e.target.checked })}
              className="rounded accent-primary-500"
            />
            <span className="text-sm text-gray-700">Show medicine images</span>
          </label>
        </div>
      </div>

      {/* Stats */}
      <div className="p-4 border-b border-gray-100">
        <h3 className="text-sm font-semibold text-gray-700 flex items-center gap-2 mb-3">
          <Activity className="w-4 h-4" />
          Model Stats
        </h3>
        <div className="grid grid-cols-2 gap-2">
          <div className="bg-gray-50 rounded-lg p-2 text-center">
            <Brain className="w-4 h-4 text-primary-500 mx-auto mb-1" />
            <p className="text-lg font-bold text-gray-800">41</p>
            <p className="text-xs text-gray-500">Diseases</p>
          </div>
          <div className="bg-gray-50 rounded-lg p-2 text-center">
            <Heart className="w-4 h-4 text-rose-500 mx-auto mb-1" />
            <p className="text-lg font-bold text-gray-800">132</p>
            <p className="text-xs text-gray-500">Symptoms</p>
          </div>
          <div className="bg-gray-50 rounded-lg p-2 text-center">
            <Pill className="w-4 h-4 text-emerald-500 mx-auto mb-1" />
            <p className="text-lg font-bold text-gray-800">11K+</p>
            <p className="text-xs text-gray-500">Medicines</p>
          </div>
          <div className="bg-gray-50 rounded-lg p-2 text-center">
            <Activity className="w-4 h-4 text-amber-500 mx-auto mb-1" />
            <p className="text-lg font-bold text-gray-800">100%</p>
            <p className="text-xs text-gray-500">Accuracy</p>
          </div>
        </div>
      </div>

      {/* Quick Prompts */}
      <div className="p-4 flex-1 overflow-y-auto">
        <h3 className="text-sm font-semibold text-gray-700 flex items-center gap-2 mb-3">
          <MessageSquare className="w-4 h-4" />
          Quick Prompts
        </h3>
        <div className="space-y-2">
          {quickPrompts.map((prompt, idx) => (
            <button
              key={idx}
              onClick={() => onQuickPrompt(prompt)}
              className="w-full text-left text-sm px-3 py-2 rounded-lg bg-gray-50 hover:bg-primary-50
                         text-gray-600 hover:text-primary-600 transition-colors truncate"
            >
              📝 {prompt}
            </button>
          ))}
        </div>
      </div>

      {/* Clear Chat */}
      <div className="p-4 border-t border-gray-100">
        <button
          onClick={onClearChat}
          className="w-full flex items-center justify-center gap-2 px-4 py-2
                     bg-gray-100 hover:bg-red-50 text-gray-600 hover:text-red-600
                     rounded-lg transition-colors"
        >
          <Trash2 className="w-4 h-4" />
          Clear Chat
        </button>
      </div>

      {/* Disclaimer */}
      <div className="p-4 bg-amber-50 border-t border-amber-100">
        <p className="text-xs text-amber-700 leading-tight">
          <strong>⚠️ Disclaimer:</strong> This is an educational AI project. NOT for actual medical diagnosis.
        </p>
      </div>
    </aside>
  );
};

export default Sidebar;
