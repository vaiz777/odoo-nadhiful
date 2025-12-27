/** @odoo-module **/

import { registry } from "@web/core/registry";
import { Component, onMounted, onWillStart, useState } from "@odoo/owl";
import { useService } from "@web/core/utils/hooks";

export class ContractDashboard extends Component {
    setup() {
        this.orm = useService("orm");
        this.state = useState({
            period: 'day',
            chartData: [],
        });

        onWillStart(async () => {
            await this.loadData();
        });

        onMounted(() => {
            this.renderChart();
        });
    }

    async loadData() {
        // Load dashboard data
        const data = await this.orm.searchRead(
            "contract.dashboard.transient",
            [],
            ["period", "chart_data"]
        );

        if (data.length > 0) {
            this.state.chartData = JSON.parse(data[0].chart_data || "[]");
        }
    }

    renderChart() {
        const ctx = document.getElementById('contractChart');
        if (!ctx) return;

        const labels = this.state.chartData.map(d => d.date);
        const data = this.state.chartData.map(d => d.count);

        new Chart(ctx, {
            type: 'line',
            data: {
                labels: labels,
                datasets: [{
                    label: 'Contracts Created',
                    data: data,
                    borderColor: 'rgb(75, 192, 192)',
                    backgroundColor: 'rgba(75, 192, 192, 0.2)',
                    tension: 0.1,
                    fill: true
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        display: true,
                        position: 'top',
                    },
                    title: {
                        display: false
                    }
                },
                scales: {
                    y: {
                        beginAtZero: true,
                        ticks: {
                            stepSize: 1
                        }
                    }
                }
            }
        });
    }
}

ContractDashboard.template = "od_rental_management.ContractDashboard";
registry.category("actions").add("contract_dashboard", ContractDashboard);