import React, { useState } from 'react';
import { PieChart, Pie, Cell, ResponsiveContainer, Legend } from 'recharts';
import { ChevronDown, ChevronUp, AlertTriangle, Pill } from 'lucide-react';

const MedicineCard = ({ medicine, showImage = true }) => {
  const [showSideEffects, setShowSideEffects] = useState(false);

  // Parse review data for chart
  const reviewData = [
    { name: 'Excellent', value: medicine.excellent_review || 33, color: '#4ade80' },
    { name: 'Average', value: medicine.average_review || 33, color: '#fbbf24' },
    { name: 'Poor', value: medicine.poor_review || 34, color: '#f87171' },
  ];

  // Parse side effects
  const sideEffects = medicine.side_effects
    ? medicine.side_effects.split(/,|\s{2,}/).filter(e => e.trim()).slice(0, 8)
    : [];

  return (
    <div className="medicine-card animate-fade-in">
      <div className="flex gap-4">
        {/* Medicine Image */}
        {showImage && (
          <div className="flex-shrink-0">
            {medicine.image_url ? (
              <img
                src={medicine.image_url}
                alt={medicine.name}
                className="w-24 h-24 object-contain rounded-lg bg-white"
                onError={(e) => {
                  e.target.onerror = null;
                  e.target.src = 'https://img.icons8.com/color/96/pill.png';
                }}
              />
            ) : (
              <div className="w-24 h-24 bg-gray-100 rounded-lg flex items-center justify-center">
                <Pill className="w-10 h-10 text-primary-400" />
              </div>
            )}
          </div>
        )}

        {/* Medicine Info */}
        <div className="flex-1 min-w-0">
          <h4 className="text-lg font-semibold text-primary-600 flex items-center gap-2">
            <Pill className="w-4 h-4" />
            {medicine.name}
          </h4>

          <div className="mt-2 space-y-1 text-sm text-gray-600">
            <p>
              <span className="font-medium text-gray-700">Composition:</span>{' '}
              {medicine.composition?.slice(0, 100)}...
            </p>
            <p>
              <span className="font-medium text-gray-700">Uses:</span>{' '}
              {medicine.uses?.slice(0, 120)}...
            </p>
            <p>
              <span className="font-medium text-gray-700">Manufacturer:</span>{' '}
              {medicine.manufacturer}
            </p>
          </div>
        </div>

        {/* Review Chart */}
        <div className="flex-shrink-0 w-36">
          <p className="text-xs font-medium text-gray-500 text-center mb-1">Reviews</p>
          <ResponsiveContainer width="100%" height={100}>
            <PieChart>
              <Pie
                data={reviewData}
                cx="50%"
                cy="50%"
                innerRadius={25}
                outerRadius={40}
                dataKey="value"
              >
                {reviewData.map((entry, index) => (
                  <Cell key={`cell-${index}`} fill={entry.color} />
                ))}
              </Pie>
              <Legend
                layout="horizontal"
                verticalAlign="bottom"
                align="center"
                iconSize={8}
                wrapperStyle={{ fontSize: '10px' }}
              />
            </PieChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* Side Effects Accordion */}
      {sideEffects.length > 0 && (
        <div className="mt-4">
          <button
            onClick={() => setShowSideEffects(!showSideEffects)}
            className="flex items-center gap-2 text-sm font-medium text-amber-600 hover:text-amber-700 transition-colors"
          >
            <AlertTriangle className="w-4 h-4" />
            Side Effects
            {showSideEffects ? (
              <ChevronUp className="w-4 h-4" />
            ) : (
              <ChevronDown className="w-4 h-4" />
            )}
          </button>

          {showSideEffects && (
            <div className="mt-2 p-3 bg-amber-50 rounded-lg border border-amber-200 animate-fade-in">
              <p className="text-xs font-medium text-amber-700 mb-2">Common Side Effects:</p>
              <ul className="space-y-1">
                {sideEffects.map((effect, idx) => (
                  <li key={idx} className="text-sm text-gray-600 flex items-start gap-2">
                    <span className="text-amber-500 mt-1">•</span>
                    {effect.trim()}
                  </li>
                ))}
              </ul>
            </div>
          )}
        </div>
      )}
    </div>
  );
};

export default MedicineCard;
