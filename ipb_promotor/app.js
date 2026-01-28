async function fetchData(url) {
  const res = await fetch(url);
  if (!res.ok) {
    console.error("Failed to fetch dataset");
    return [];
  }

  const textData = await res.text();
  const lines = textData.trim().split("\n");
  return lines
    .map((x) => {
      try {
        return JSON.parse(x);
      } catch (x) {
        return null;
      }
    })
    .filter((x) => x !== null);
}

document.addEventListener("alpine:init", () => {
  Alpine.data("app", () => ({
    // static dataset
    dataSet: {},
    dataKeywords: {},
    // UI state
    elemChartTrend: null,
    elemNetwork: null,
    showKeywords: [],
    showAdjacent: false,

    async init() {
      // load dataset and keywords
      const dataset = await fetchData("dataset.json");
      this.dataSet = dataset.reduce((prev, current) => {
        prev[current.node_id] = current;
        return prev;
      }, {});

      const keywords = await fetchData("keywords.json");
      this.dataKeywords = keywords.reduce((prev, current) => {
        prev[current.keyword_id] = current.keyword;
        return prev;
      }, {});

      // populate select items
      const selectDosen = new Choices(document.getElementById("node-id"), {
        searchResultLimit: 7,
        fuseOptions: {},
      });

      selectDosen.setChoices(
        dataset.map((x) => ({
          value: x.node_id,
          label: `${x.name} | Degree=${x.degree.toFixed(4)} Eigenvector=${x.eigenvector.toFixed(4)}`,
        })),
      );

      // modal close
      (
        document.querySelectorAll(
          ".modal-background, .modal-close, .modal-card-head .delete, .modal-card-foot .button",
        ) || []
      ).forEach(($close) => {
        $close.addEventListener("click", () => {
          const modal = document.getElementById("modal-help");
          modal.classList.remove("is-active");
        });
      });
    },

    onselect(node_id) {
      const item = this.dataSet[node_id];
      if (!item) {
        return;
      }

      // --- keywords
      this.showKeywords = _.reverse(
        _.sortBy(
          Object.entries(item.keywords).map(([k, v]) => ({
            keyword: this.dataKeywords[k],
            count: v,
          })),
          (x) => x.v,
        ),
      );

      // --- publication per year chart
      if (this.elemChartTrend) {
        this.elemChartTrend.destroy();
      }

      this.elemChartTrend = new Chart(document.getElementById("year-chart"), {
        type: "bar",
        data: {
          labels: Object.keys(item.years),
          datasets: [
            {
              label: "# of Publication",
              data: Object.values(item.years),
              borderWidth: 1,
            },
          ],
        },
        options: {
          scales: {
            y: {
              beginAtZero: true,
            },
          },
        },
      });

      // --- network visualization
      // level 1 - the selected researcher
      let nodes = item.adjacent_node_ids.map((x) => ({
        id: x,
        label: this.dataSet[x].name,
        value: 30,
        color: "yellow",
      }));
      nodes.push({
        id: item.node_id,
        label: item.name,
        value: 50,
        color: "red",
      });

      let edges = item.adjacent_node_ids.map((x, i) => ({
        from: item.node_id,
        to: x,
        value: item.adjacent_node_counts[i],
        length: 300,
      }));

      // level 2 - adjacent
      if (this.showAdjacent) {
        for (const node_id of item.adjacent_node_ids) {
          const ci = this.dataSet[node_id];

          nodes.push(
            ...ci.adjacent_node_ids.map((x) => ({
              id: x,
              label: this.dataSet[x].name,
              value: 20,
            })),
          );

          edges.push(
            ...ci.adjacent_node_ids.map((x, i) => ({
              from: ci.node_id,
              to: x,
              value: ci.adjacent_node_counts[i],
            })),
          );
        }

        nodes = _.uniqBy(nodes, (x) => x.id);
        edges = _.uniqBy(edges, (x) => `${x.from}_${x.to}`);
      }

      // render the network
      this.elemNetwork = new vis.Network(
        document.getElementById("network"),
        {
          nodes: new vis.DataSet(nodes),
          edges: new vis.DataSet(edges),
        },
        {
          // layout and physics optimized for performance
          layout: {
            improvedLayout: false,
          },
          physics: {
            enabled: true,
            barnesHut: {
              gravitationalConstant: -50000,
            },
            stabilization: {
              enabled: false,
            },
          },
          // node scaling
          nodes: {
            scaling: {
              min: 10,
              max: 50,
              label: {
                enabled: true,
                min: 15,
                max: 40,
                maxVisible: 40,
                drawThreshold: 5,
              },
            },
          },
          // edge scaling
          edges: {
            width: 2,
            smooth: false, // straight lines to improve performance
            scaling: {
              min: 1,
              max: 20,
              label: { enabled: true },
            },
          },
        },
      );
    },

    openHelp() {
      const modal = document.getElementById("modal-help");
      modal.classList.add("is-active");
    },

    closeHelp() {
      const modal = document.getElementById("modal-help");
      modal.classList.remove("is-active");
    },
  }));
});
