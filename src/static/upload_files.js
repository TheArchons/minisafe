async function upload_part(part, url) {
    const response = await fetch(url, {
        method: "PUT",
        body: part
    })

    return response.headers.get('Etag').slice(1, -1);
}

async function upload_file(file) {
    const response = await fetch("/api/upload/start", {
        method: "POST",
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({
            name: file.name,
            size: file.size
        })
    })

    const data = await response.json()
    let uploads = []
    let offset = 0;

    for (const { url, size } of data.file_parts) {
        uploads.push(upload_part(file.slice(offset, offset + size), url));
        offset += size
    }

    return await Promise.all(uploads);
}

async function complete_upload(upload) {

}

async function upload_files(form) {
    let uploads = []
    for (const file of form.files.files) {
        uploads.push(upload_file(file))
    }

    uploads = await Promise.all(uploads);
    let complete_uploads = []

    for (let upload of uploads) {
        complete_uploads.push(complete_upload(upload));
    }

    console.log(await Promise.all(complete_uploads));
}
