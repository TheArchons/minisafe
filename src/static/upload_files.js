async function upload_part(part, url, table_row, td, parts_status) {
    const response = await fetch(url, {
        method: "PUT",
        body: part
    })

    parts_status.num_completed += 1;
    td.textContent = `${parts_status.num_completed}/${parts_status.total}`;


    return response.headers.get('Etag').slice(1, -1);
}

async function upload_file(file) {
    const response = await fetch("/api/upload/start", {
        method: "POST",
        headers: {
            "Content-Type": "application/json"
        },
        body: JSON.stringify({
            name: file.name,
            type: file.type,
            size: file.size
        })
    })

    const data = await response.json()

    // Add row to result-table
    const table_body = document.getElementById("result-table-body");
    const table_row = table_body.insertRow()

    const th = document.createElement('th');
    th.textContent = file.name;
    table_row.appendChild(th);
    const td = document.createElement('td');
    td.textContent = `0/${data.file_parts.length}`
    table_row.appendChild(td);

    // information for upload_part to update the td count when its completed
    const parts_status = {
        num_completed: 0,
        total: data.file_parts.length
    }

    let uploads = []
    let offset = 0;

    for (const { url, size } of data.file_parts) {
        uploads.push(upload_part(
            file.slice(offset, offset + size),
            url,
            table_row,
            td,
            parts_status
        ));
        offset += size
    }

    let url = await complete_upload(data.file_id, await Promise.all(uploads))

    table_row.classList.add('result-table-row-complete');
    const a = document.createElement('a');
    a.href = url;
    a.textContent = file.name;
    a.target = "_blank"
    th.textContent = "";
    th.appendChild(a);

    return url
}

async function complete_upload(file_id, etags) {
    const response = await fetch("/api/upload/complete", {
        method: "POST",
        headers: {
            "Content-Type": "application/json"
        },
        body: JSON.stringify({
            file_id: file_id,
            etags: etags
        })
    })

    const data = await response.json()
    return data.url
}

async function upload_files(form) {
    for (const file of form.files.files) {
        upload_file(file)
    }

    form.files.value = ""; // clear the form
}
