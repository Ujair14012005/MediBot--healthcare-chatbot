import React, { useState } from 'react';
import { PieChart, Pie, Cell, ResponsiveContainer } from 'recharts';
import { ChevronDown, ChevronUp, Stethoscope, Shield, User, AlertCircle } from 'lucide-react';
import MedicineCard from './MedicineCard';

const ConfidenceGauge = ({ confidence }) => {
  const percentage = Math.round(confidence * 100);
  const data = [
    { value: percentage },
    { value: 100 - percentage },
  ];

  const getColor = () => {
    if (percentage >= 70) return '#4ade80';
    if (percentage >= 40) return '#fbbf24';
    return '#f87171';
  };

  return (
    <div className="relative w-28 h-28">
      <ResponsiveContainer>
        <PieChart>
          <Pie
            data={data}
            startAngle={180}
            endAngle={0}
            innerRadius={35}
            outerRadius={50}
            dataKey="value"
          >
            <Cell fill={getColor()} />
            <Cell fill="#e5e7eb" />
          </Pie>
        </PieChart>
      </ResponsiveContainer>
      <div className="absolute inset-0 flex items-center justify-center mt-2">
        <span className="text-xl font-bold text-gray-700">{percentage}%</span>
      </div>
    </div>
  );
};

const getSeverityClass = (severity) => {
  const lower = severity?.toLowerCase() || '';
  if (lower.includes('critical')) return 'severity-critical';
  if (lower.includes('severe')) return 'severity-severe';
  if (lower.includes('moderate')) return 'severity-moderate';
  return 'severity-mild';
};

const DiagnosisResult = ({ prediction, medicines, index, showImages }) => {
  const [showMedicines, setShowMedicines] = useState(index === 0);

  return (
    <div className="card animate-fade-in">
      {/* Disease Header */}
      <div className="flex items-start justify-between gap-4">
        <div className="flex-1">
          <div className="flex items-center gap-3 flex-wrap">
            <h3 className="text-xl font-bold text-gray-800 flex items-center gap-2">
              <Stethoscope className="w-5 h-5 text-primary-500" />
              {prediction.disease}
            </h3>
            <span className={getSeverityClass(prediction.severity)}>
              {prediction.severity}
            </span>
          </div>

          <p className="mt-3 text-gray-600 leading-relaxed">
            {prediction.description}
          </p>

          <div className="mt-3 flex items-center gap-2 text-sm text-gray-500">
            <User className="w-4 h-4" />
            <span className="font-medium">Recommended Specialist:</span>
            <span className="text-primary-600">{prediction.specialist}</span>
          </div>
        </div>

        {/* Confidence Gauge */}
        <div className="flex-shrink-0 text-center">
          <p className="text-xs text-gray-500 mb-1">Confidence</p>
          <ConfidenceGauge confidence={prediction.confidence} />
        </div>
      </div>

      {/* Precautions */}
      {prediction.precautions && prediction.precautions.length > 0 && (
        <div className="mt-5">
          <h4 className="text-sm font-semibold text-gray-700 flex items-center gap-2 mb-3">
            <Shield className="w-4 h-4 text-amber-500" />
            Precautions
          </h4>
          <div className="space-y-2">
            {prediction.precautions.slice(0, 4).map((prec, idx) => (
              <div key={idx} className="precaution-item text-sm">
                • {prec}
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Medicines Section */}
      {medicines && medicines.length > 0 && (
        <div className="mt-5 pt-5 border-t border-gray-100">
          <button
            onClick={() => setShowMedicines(!showMedicines)}
            className="flex items-center gap-2 text-primary-600 font-semibold hover:text-primary-700 transition-colors"
          >
            <AlertCircle className="w-4 h-4" />
            Recommended Medicines ({medicines.length})
            {showMedicines ? (
              <ChevronUp className="w-4 h-4" />
            ) : (
              <ChevronDown className="w-4 h-4" />
            )}
          </button>

          {showMedicines && (
            <div className="mt-4 space-y-4">
              {medicines.map((med, idx) => (
                <MedicineCard key={idx} medicine={med} showImage={showImages} />
              ))}
            </div>
          )}
        </div>
      )}
    </div>
  );
};

export default DiagnosisResult;
