function taskManager() {
    return {
        tasks: [],
        isLoading: false,
        isDarkMode: localStorage.getItem('theme') === 'dark' || false,
        showCreateModal: false,
        showEditModal: false,
        currentTask: {},
        searchTerm: '',
        filters: {
            status: '',
            priority: '',
            due_date: '',
            overdue: false,
            externalOnly: false
        },

        // Performance optimizations
        pagination: {
            todo: { page: 1, limit: 50, total: 0 },
            doing: { page: 1, limit: 50, total: 0 },
            done: { page: 1, limit: 50, total: 0 }
        },
        filteredTasks: {
            todo: [],
            doing: [],
            done: []
        },

        // Debounced search
        searchDebounceTimer: null,

        // Drag & Drop variables
        draggedTask: null,
        dragOverColumn: null,

        init() {
            this.loadTasks();
            this.initTheme();
            this.setupInfiniteScroll();
        },

        // Inicializar tema
        initTheme() {
            if (this.isDarkMode) {
                document.documentElement.setAttribute('data-theme', 'dark');
            } else {
                document.documentElement.removeAttribute('data-theme');
            }
        },

        // Toggle tema
        toggleTheme() {
            this.isDarkMode = !this.isDarkMode;
            if (this.isDarkMode) {
                document.documentElement.setAttribute('data-theme', 'dark');
                localStorage.setItem('theme', 'dark');
            } else {
                document.documentElement.removeAttribute('data-theme');
                localStorage.setItem('theme', 'light');
            }
        },

        // Filtrar tarefas com performance otimizada
        filterTasks() {
            // Quando filtros mudam, recarregar da API
            this.loadTasks();
        },

        // Atualizar contadores de paginação
        updatePaginationCounts() {
            this.pagination.todo.total = this.tasks.filter(task => task.status === 'todo').length;
            this.pagination.doing.total = this.tasks.filter(task => task.status === 'doing').length;
            this.pagination.done.total = this.tasks.filter(task => task.status === 'done').length;
        },        // Busca otimizada em tarefas
        taskMatchesSearch(task, searchTerm) {
            return task.title.toLowerCase().includes(searchTerm) ||
                (task.description && task.description.toLowerCase().includes(searchTerm)) ||
                (task.tags && task.tags.toLowerCase().includes(searchTerm));
        },

        // Verificar se tarefa está atrasada
        isTaskOverdue(task) {
            if (!task.due_date) return false;
            const today = new Date();
            const dueDate = new Date(task.due_date);
            return dueDate < today && task.status !== 'done';
        },

        // Search com debounce para performance
        searchTasks() {
            clearTimeout(this.searchDebounceTimer);
            this.searchDebounceTimer = setTimeout(() => {
                this.filterTasks();
            }, 300);
        },

        // Setup infinite scroll
        setupInfiniteScroll() {
            // Implementar scroll infinito para grandes volumes
            const observer = new IntersectionObserver((entries) => {
                entries.forEach(entry => {
                    if (entry.isIntersecting) {
                        const status = entry.target.dataset.status;
                        this.loadMoreTasks(status);
                    }
                });
            }, { threshold: 0.1 });

            // Observar elementos de carregamento de cada coluna
            setTimeout(() => {
                ['todo', 'doing', 'done'].forEach(status => {
                    const element = document.querySelector(`[data-load-more="${status}"]`);
                    if (element) observer.observe(element);
                });
            }, 1000);
        },

        // Carregar mais tarefas para uma coluna específica
        loadMoreTasks(status) {
            const totalTasks = this.tasks.filter(task => task.status === status).length;
            const currentPage = this.pagination[status];
            if (currentPage.page * currentPage.limit >= totalTasks) return;

            currentPage.page++;
            console.log(`Loading more ${status} tasks - page ${currentPage.page}`);
        },

        async loadTasks() {
            try {
                const params = new URLSearchParams();

                // Add filters to params
                if (this.filters.status) params.append('status', this.filters.status);
                if (this.filters.priority) params.append('priority', this.filters.priority);
                if (this.filters.due_date) params.append('due_date', this.filters.due_date);
                if (this.filters.overdue) params.append('overdue', 'true');
                if (this.filters.externalOnly) params.append('external_only', 'true');
                if (this.searchTerm) params.append('q', this.searchTerm);

                const response = await fetch(`/api/tasks?${params}`);

                if (response.ok) {
                    const data = await response.json();
                    this.tasks = data;
                    console.log('Tasks loaded:', data.length, 'External filter:', this.filters.externalOnly);

                    // Atualizar contadores de paginação
                    this.updatePaginationCounts();
                } else {
                    this.showError('Erro ao carregar tarefas');
                }
            } catch (error) {
                console.error('Error loading tasks:', error);
                this.showError('Erro ao conectar com o servidor');
            }
        },

        // Métodos otimizados para obter tarefas visíveis com paginação
        getTodoTasks() {
            const filtered = this.tasks.filter(task => task.status === 'todo');
            const limit = this.pagination.todo.page * this.pagination.todo.limit;
            console.log('getTodoTasks - total:', filtered.length, 'showing:', Math.min(limit, filtered.length));
            return filtered.slice(0, limit);
        },

        getDoingTasks() {
            const filtered = this.tasks.filter(task => task.status === 'doing');
            const limit = this.pagination.doing.page * this.pagination.doing.limit;
            console.log('getDoingTasks - total:', filtered.length, 'showing:', Math.min(limit, filtered.length));
            return filtered.slice(0, limit);
        },

        getDoneTasks() {
            const filtered = this.tasks.filter(task => task.status === 'done');
            const limit = this.pagination.done.page * this.pagination.done.limit;
            console.log('getDoneTasks - total:', filtered.length, 'showing:', Math.min(limit, filtered.length));
            return filtered.slice(0, limit);
        },

        // Verificar se há mais tarefas para carregar
        hasMoreTasks(status) {
            const totalTasks = this.tasks.filter(task => task.status === status).length;
            const current = this.pagination[status];
            return (current.page * current.limit) < totalTasks;
        },

        resetCurrentTask() {
            this.currentTask = {
                title: '',
                description: '',
                status: 'todo',
                priority: 'medium',
                due_date: '',
                tags: '',
                estimated_minutes: ''
            };
        },

        createTask() {
            this.resetCurrentTask();
            this.showCreateModal = true;
        },

        editTask(task) {
            this.currentTask = { ...task };
            // Convert datetime format for input field
            if (this.currentTask.due_date) {
                this.currentTask.due_date = new Date(this.currentTask.due_date)
                    .toISOString().slice(0, 16);
            }
            this.showEditModal = true;
        },

        async saveTask() {
            try {
                const taskData = { ...this.currentTask };

                // Convert datetime format back
                if (taskData.due_date) {
                    taskData.due_date = new Date(taskData.due_date).toISOString();
                }

                // Remove empty fields
                Object.keys(taskData).forEach(key => {
                    if (taskData[key] === '' || taskData[key] === null) {
                        delete taskData[key];
                    }
                });

                let response;
                if (this.showEditModal) {
                    // Update existing task
                    response = await fetch(`/api/tasks/${taskData.id}`, {
                        method: 'PUT',
                        headers: {
                            'Content-Type': 'application/json'
                        },
                        body: JSON.stringify(taskData)
                    });
                } else {
                    // Create new task
                    delete taskData.id; // Remove id for creation
                    response = await fetch('/api/tasks', {
                        method: 'POST',
                        headers: {
                            'Content-Type': 'application/json'
                        },
                        body: JSON.stringify(taskData)
                    });
                }

                if (response.ok) {
                    this.closeModal();
                    await this.loadTasks();
                    this.showSuccess(this.showEditModal ? 'Tarefa atualizada!' : 'Tarefa criada!');
                } else {
                    const error = await response.json();
                    this.showError(error.detail || 'Erro ao salvar tarefa');
                }
            } catch (error) {
                console.error('Error saving task:', error);
                this.showError('Erro ao conectar com o servidor');
            }
        },

        async moveTask(task, newStatus) {
            try {
                const response = await fetch(`/api/tasks/${task.id}`, {
                    method: 'PUT',
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify({ status: newStatus })
                });

                if (response.ok) {
                    await this.loadTasks();
                    this.showSuccess('Status atualizado!');
                } else {
                    this.showError('Erro ao atualizar status');
                }
            } catch (error) {
                console.error('Error moving task:', error);
                this.showError('Erro ao conectar com o servidor');
            }
        },

        async deleteTask(taskId) {
            if (!confirm('Tem certeza que deseja excluir esta tarefa?')) {
                return;
            }

            try {
                const response = await fetch(`/api/tasks/${taskId}`, {
                    method: 'DELETE'
                });

                if (response.ok) {
                    await this.loadTasks();
                    this.showSuccess('Tarefa excluída!');
                } else {
                    this.showError('Erro ao excluir tarefa');
                }
            } catch (error) {
                console.error('Error deleting task:', error);
                this.showError('Erro ao conectar com o servidor');
            }
        },

        searchTasks() {
            clearTimeout(this.searchDebounceTimer);
            this.searchDebounceTimer = setTimeout(() => {
                this.filterTasks();
            }, 300);
        },

        clearFilters() {
            this.filters = {
                status: '',
                priority: '',
                due_date: '',
                overdue: false,
                externalOnly: false
            };
            this.searchTerm = '';
            // Reset pagination
            this.pagination.todo.page = 1;
            this.pagination.doing.page = 1;
            this.pagination.done.page = 1;
            this.loadTasks();
        },

        closeModal() {
            this.showCreateModal = false;
            this.showEditModal = false;
            this.resetCurrentTask();
        },

        getPriorityClass(priority) {
            const classes = {
                'low': 'bg-gray-100 text-gray-800',
                'medium': 'bg-yellow-100 text-yellow-800',
                'high': 'bg-red-100 text-red-800'
            };
            return `px-2 py-1 text-xs rounded-full ${classes[priority] || classes.medium}`;
        },

        getPriorityText(priority) {
            const texts = {
                'low': 'Baixa',
                'medium': 'Média',
                'high': 'Alta'
            };
            return texts[priority] || 'Média';
        },

        formatDate(dateString) {
            if (!dateString) return '';

            const date = new Date(dateString);
            const now = new Date();
            const today = new Date(now.getFullYear(), now.getMonth(), now.getDate());
            const taskDate = new Date(date.getFullYear(), date.getMonth(), date.getDate());

            const diffTime = taskDate - today;
            const diffDays = Math.ceil(diffTime / (1000 * 60 * 60 * 24));

            if (diffDays === 0) {
                return `Hoje ${date.toLocaleTimeString('pt-BR', { hour: '2-digit', minute: '2-digit' })}`;
            } else if (diffDays === 1) {
                return `Amanhã ${date.toLocaleTimeString('pt-BR', { hour: '2-digit', minute: '2-digit' })}`;
            } else if (diffDays === -1) {
                return `Ontem ${date.toLocaleTimeString('pt-BR', { hour: '2-digit', minute: '2-digit' })}`;
            } else if (diffDays < 0) {
                return `${Math.abs(diffDays)} dias atrasado`;
            } else {
                return date.toLocaleDateString('pt-BR');
            }
        },

        showSuccess(message) {
            this.showNotification(message, 'success');
        },

        showError(message) {
            this.showNotification(message, 'error');
        },

        showNotification(message, type) {
            // Create notification element
            const notification = document.createElement('div');
            notification.className = `fixed top-4 right-4 p-4 rounded-lg text-white z-50 ${type === 'success' ? 'bg-green-500' : 'bg-red-500'
                }`;
            notification.textContent = message;

            document.body.appendChild(notification);

            // Remove after 3 seconds
            setTimeout(() => {
                notification.remove();
            }, 3000);
        },

        // Drag & Drop functions
        handleDragStart(event, task) {
            this.draggedTask = task;
            event.dataTransfer.effectAllowed = 'move';

            // Create a custom drag image (preview)
            const dragImage = event.target.cloneNode(true);
            dragImage.style.transform = 'rotate(5deg)';
            dragImage.style.opacity = '0.8';
            dragImage.style.boxShadow = '0 10px 25px rgba(0,0,0,0.3)';
            document.body.appendChild(dragImage);
            event.dataTransfer.setDragImage(dragImage, 50, 30);

            // Remove the temporary element after drag starts
            setTimeout(() => {
                if (document.body.contains(dragImage)) {
                    document.body.removeChild(dragImage);
                }
            }, 100);

            // Add visual feedback to original card
            setTimeout(() => {
                event.target.style.opacity = '0.4';
                event.target.style.transform = 'scale(0.95)';
            }, 0);

            // Add drag cursor to body
            document.body.style.cursor = 'grabbing';

            console.log('Dragging task:', task.title);
        },

        handleDragEnd(event) {
            // Reset visual state
            event.target.style.opacity = '';
            event.target.style.transform = '';
            this.draggedTask = null;
            this.dragOverColumn = null;
            document.body.style.cursor = '';

            // Remove any remaining drag styles from all columns
            document.querySelectorAll('.kanban-column').forEach(col => {
                col.classList.remove('ring-2', 'ring-blue-300', 'ring-yellow-300', 'ring-green-300', 'bg-blue-50', 'bg-yellow-50', 'bg-green-50');
            });

            console.log('Drag ended');
        },

        async handleDrop(event, newStatus) {
            event.preventDefault();

            if (!this.draggedTask) {
                console.log('No task being dragged');
                return;
            }

            const task = this.draggedTask;
            const oldStatus = task.status;

            console.log(`Attempting to move "${task.title}" from ${oldStatus} to ${newStatus}`);

            // Don't do anything if dropping in the same column
            if (oldStatus === newStatus) {
                console.log('Dropped in same column, no action needed');
                this.handleDragEnd(event);
                return;
            }

            try {
                // Show loading feedback
                this.showSuccess('Movendo tarefa... ⏳');

                // Update task status via API
                const response = await fetch(`/api/tasks/${task.id}`, {
                    method: 'PUT',
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify({ status: newStatus })
                });

                if (response.ok) {
                    // Update local task
                    task.status = newStatus;

                    // Reload tasks to ensure consistency
                    await this.loadTasks();

                    // Show success message with emojis
                    const statusNames = {
                        'todo': 'A Fazer',
                        'doing': 'Em Progresso',
                        'done': 'Concluído'
                    };

                    const emojis = {
                        'todo': '📋',
                        'doing': '⚡',
                        'done': '✅'
                    };

                    this.showSuccess(`${emojis[newStatus]} Tarefa movida para "${statusNames[newStatus]}"!`);
                    console.log('Task moved successfully');
                } else {
                    this.showError('❌ Erro ao mover tarefa');
                    console.error('Failed to move task:', response.status);
                }
            } catch (error) {
                console.error('Error moving task:', error);
                this.showError('❌ Erro ao conectar com o servidor');
            }

            // Clean up drag state
            this.handleDragEnd(event);
        },

        // Helper function to check if task can be dropped in column
        canDropInColumn(status) {
            return this.draggedTask && this.draggedTask.status !== status;
        },

        // Função para sincronizar tarefas da API externa
        async syncExternalTasks() {
            this.isLoading = true;

            try {
                const response = await fetch('/api/sync-external-issues/', { method: 'POST' });

                if (response.ok) {
                    this.showSuccess('Sincronização concluída com sucesso!');
                    // Recarregar as tarefas após a sincronização
                    await this.loadTasks();
                } else {
                    const error = await response.text();
                    this.showError(`Erro na sincronização: ${error}`);
                }
            } catch (error) {
                console.error('Erro na sincronização:', error);
                this.showError('Erro na sincronização. Verifique a conexão.');
            } finally {
                this.isLoading = false;
            }
        }
    }
}
