// ecosystem.config.js
module.exports = {
  apps: [{
    name        : "copy_paste_lotes",
    script      : "./copy_paste_lotes.py",
    interpreter : "python3",

    autorestart : false,

    // Este exemplo inicia o script todo dia às 02:30 da manhã.
    cron_restart: "30 2 * * *",

    watch       : false,
    // Garante que os logs do script sejam tratados pelo PM2
    log_date_format: "YYYY-MM-DD HH:mm:ss Z",
  }]
};