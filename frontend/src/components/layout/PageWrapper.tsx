import React, { useState } from 'react';
import Navbar from './Navbar';
import Sidebar from './Sidebar';
import { usePapers } from '../../store/PapersContext';

export interface PageWrapperProps {
  children: React.ReactNode;
  apiStatus?: string;
}

export const PageWrapper: React.FC<PageWrapperProps> = ({
  children,
  apiStatus = 'ok',
}) => {
  const [isMobileSidebarOpen, setIsMobileSidebarOpen] = useState(false);
  const { papers } = usePapers();

  return (
    <div className="h-screen w-full bg-background text-on-surface flex flex-col font-ui selection:bg-primary selection:text-on-primary overflow-hidden">
      <Navbar
        apiStatus={apiStatus}
        onToggleSidebar={() => setIsMobileSidebarOpen(!isMobileSidebarOpen)}
      />

      <div className="mt-16 flex-1 flex w-full h-[calc(100vh-4rem)] overflow-hidden">
        <Sidebar
          paperCount={papers.length}
          isOpenMobile={isMobileSidebarOpen}
          onCloseMobile={() => setIsMobileSidebarOpen(false)}
        />

        <main className="flex-1 h-full max-w-[1400px] w-full mx-auto px-4 sm:px-6 lg:px-8 py-6 space-y-6 overflow-y-auto">
          {children}
        </main>
      </div>
    </div>
  );
};

export default PageWrapper;
